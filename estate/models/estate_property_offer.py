from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Property Offer for Estate Property"
    _order = "price desc"

    price = fields.Float(required=True)
    status = fields.Selection(
        [("accepted", "Accepted"), ("refused", "Refused")],
        copy=False,
        readonly=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        required=True,
    )
    property_id = fields.Many2one("estate.property", required=True)
    crm_id = fields.Many2one("crm.lead")
    property_type_id = fields.Many2one(
        related="property_id.property_type_id", store=True
    )
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        "Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    _check_offer_price = models.Constraint(
        "CHECK (price > 0.0)",
        "Offer price must be strictly positive",
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for offer in self:
            create_date = offer.create_date or fields.Date.today()
            offer.date_deadline = fields.Date.add(
                fields.Date.to_date(create_date), days=offer.validity
            )

    def _inverse_date_deadline(self):
        for offer in self:
            create_date = offer.create_date or fields.Date.today()
            offer.validity = (
                offer.date_deadline - fields.Date.to_date(create_date)
            ).days

    @api.model_create_multi
    def create(self, vals_list):
        if vals_list:
            property_id = self.env["estate.property"].browse(
                vals_list[0].get("property_id")
            )
            best_price = property_id.best_price

            for vals in vals_list:
                if vals.get("price", 0.0) < best_price:
                    raise ValidationError(
                        self.env._(
                            "Can't add this offer, price is lower than an existing offer."
                        )
                    )
            property_id.state = "offer_received"
            offers = super().create(vals_list)
            for offer in offers:
                lead_id = self.env["crm.lead"].create(
                    {
                        "name": property_id.name,
                        "user_id": self.env.user.id,
                        "partner_id": offer.partner_id.id,
                        "expected_revenue": offer.price,
                    }
                )
                offer.crm_id = lead_id

        return offers

    @api.ondelete(at_uninstall=False)
    def unlink_offer(self):
        if len(self.property_id.offer_ids) == len(self):
            self.property_id.state = "new"

    def action_accept(self):
        for record in self:
            refused_offer = record.property_id.offer_ids - record
            refused_offer.status = "refused"
            refused_offer.crm_id.action_set_lost()
            record.status = "accepted"
            record.crm_id.action_set_won()
            record.property_id.buyer_id = record.partner_id
            record.property_id.selling_price = record.price
            record.property_id.state = "offer_accepted"

    def action_refuse(self):
        for record in self:
            record.status = "refused"
