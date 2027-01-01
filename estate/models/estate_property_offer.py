from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Real Estate Property Offer'
    _rec_name = 'property_id'
    _order = "price desc"

    currency_id = fields.Many2one(
        related="property_id.currency_id"
    )
    price = fields.Monetary(
        required=True
    )
    status = fields.Selection(
        copy=False,
        selection=[
            ('accepted', "Accepted"),
            ('refused', "Refused")
        ]
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        required=True
    )
    property_id = fields.Many2one(
        comodel_name="estate.property",
        required=True
    )
    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True
    )
    validity = fields.Integer(
        default=7,
        string="Validity (days)"
    )
    date_deadline = fields.Date(
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
        string="Deadline",
        store=True
    )

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "Price must be strictly positive"
    )

    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for offer in self:
            start = (offer.create_date or fields.Datetime.now()).date()
            offer.date_deadline = fields.Date.add(
                start,
                days=offer.validity
            )

    def _inverse_date_deadline(self):
        for offer in self.filtered("date_deadline"):
            start = (offer.create_date or fields.Datetime.now()).date()
            offer.validity = (offer.date_deadline - start).days

    @api.model_create_multi
    def create(self, vals_list):
        """Reject lower offers, then move new properties to 'offer_received'."""

        # Check if the property is already sold
        property_ids = [v["property_id"] for v in vals_list if v.get("property_id")]
        properties = self.env["estate.property"].browse(property_ids)
        if any(record.state in ('sold', 'cancelled') for record in properties):
            raise UserError(self.env._(
                "You cannot add an offer to a sold or cancelled property."
            ))

        # Check new prices for each offer
        best_prices = {}
        for vals in vals_list:
            prop = self.env["estate.property"].browse(vals["property_id"])
            best = best_prices.get(prop.id, prop.best_price)
            if vals["price"] < best:
                raise UserError(
                    self.env._(
                        "The price must be at least %.2f",
                        best
                    )
                )
            best_prices[prop.id] = vals["price"]

        # Create new offers
        offers = super().create(vals_list)
        offers.property_id.filtered(
            lambda p: p.state == "new"
        ).write({"state": "offer_received"})

        # Schedule Call Activity from salesperson to buyer for each offer created
        activity_deadline = fields.Date.context_today(self) + timedelta(days=2)
        for offer in offers:
            offer.property_id.activity_schedule(
                act_type_xmlid="mail.mail_activity_data_call",
                date_deadline=activity_deadline,
                summary=self.env._("Call %s", offer.partner_id.name),
                user_id=offer.property_id.salesperson_id.id or self.env.uid
            )

        return offers

    def action_accepted(self):
        """ Accept current offer and update property state """

        self.ensure_one()

        self._check_property_open()

        # Refuse other offers except current
        (self.property_id.offer_ids - self).write({"status": "refused"})

        # Update property information for offer acceptance
        self.property_id.write({
            "buyer_id": self.partner_id.id,
            "selling_price": self.price,
            "state": "offer_accepted"
        })

        # Mark current offer accepted
        self.status = "accepted"

        # Drop offer acceptance message in chatter
        self.property_id.message_post(
            body=self.env._("Offer accepted")
        )

    def action_refused(self):
        """ Refuse current offer and update property state """

        self.ensure_one()

        self._check_property_open()

        if self.status == "accepted":
            self.property_id.write({
                "buyer_id": False,
                "selling_price": 0,
                "state": "offer_received"
            })

        self.status = "refused"

        # Inform user all offers on current property are refused
        if all(
            offer.status == "refused"
            for offer in self.property_id.offer_ids
        ):
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "message": self.env._(
                        "All offers for this property are refused."
                    ),
                    "type": "info",
                    "next": {
                        "type": "ir.actions.client",
                        "tag": "soft_reload"
                    }
                }
            }

    def _check_property_open(self):
        if any(o.property_id.state in ("sold", "cancelled") for o in self):
            raise UserError(self.env._("This property is closed."))

    @api.ondelete(at_uninstall=False)
    def _unlink_except_accepted(self):
        """ Raise if user tries to delete accepted offer """
        for offer in self:
            if offer.status == "accepted":
                raise UserError(
                    self.env._("Accepted offer cannot be deleted.")
                )

    @api.ondelete(at_uninstall=False)
    def _unlink_reset_property_state(self):
        """ Reset property state back to new if all offers on
        current property are deleted
        """

        for prop in self.property_id:
            if not (prop.offer_ids - self) and prop.state == "offer_received":
                prop.state = "new"

    @api.model
    def _cron_expire_offers(self, batch_size=100):
        """ Refuse pending offers whose deadline has passed
        """

        # Domain for offers whose status is not set and deadline has passed
        domain = [
            ("status", "=", False),
            ("date_deadline", "<", fields.Date.today())
        ]

        # Search expired offers
        expired_offers = self.search(domain, limit=batch_size)

        # Lock free offers (skip locked ones) and recheck they still match
        expired_offers = expired_offers.try_lock_for_update().filtered_domain(domain)

        # Mark offers refused
        expired_offers.write({"status": "refused"})

        # Commit refused and log remaining offers
        self.env["ir.cron"]._commit_progress(
            len(expired_offers),
            remaining=self.search_count(domain)
        )
