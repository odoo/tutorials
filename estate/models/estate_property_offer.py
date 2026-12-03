from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(
        [("accepted", "Accepted"), ("refuse", "Refused")],
        copy=False,
    )
    validity = fields.Integer(default=7)

    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)

    date_deadline = fields.Date(
        compute="_compute_deadline",
        inverse="_inverse_date_deadline",
    )
    property_type_id = fields.Many2one(
        "estate.property.type",
        related="property_id.property_type_id",
        store=True,
    )

    _check_offer_price = models.Constraint(
        "CHECK(price > 0)",
        "The offer price of property must be positive.",
    )

    @api.depends("validity", "create_date")
    def _compute_deadline(self):
        for record in self:
            create_date = record.create_date or fields.Date.today()
            record.date_deadline = fields.Date.add(
                fields.Date.to_date(create_date), days=record.validity
            )

    def _inverse_date_deadline(self):
        for record in self:
            if not record.date_deadline:
                raise UserError(self.env._("Please enter a valid deadline date."))
            create_date = record.create_date or fields.Date.today()
            record.validity = (
                record.date_deadline - fields.Date.to_date(create_date)
            ).days

    @api.constrains("validity")
    def _check_validity_and_create_date(self):
        for record in self:
            if record.validity < 0:
                raise ValidationError(self.env._("Invalid validity period."))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property_rec = self.env["estate.property"].browse(vals.get("property_id"))
            if property_rec:
                if property_rec.state in ("offer_accepted", "sold", "canceled"):
                    raise UserError(
                        self.env._(
                            "You cannot add an offer to a property that is already accepted, sold, or canceled."
                        )
                    )
                if (
                    float_compare(
                        vals.get("price", 0.0),
                        property_rec.best_price,
                        precision_rounding=0.01,
                    )
                    < 0
                ):
                    raise UserError(
                        self.env._(
                            "Offer price can't be less than %s",
                            property_rec.best_price,
                        )
                    )
        offers = super().create(vals_list)
        offers.mapped("property_id").filtered(lambda p: p.state == "new").write(
            {"state": "offer_received"}
        )
        return offers

    @api.ondelete(at_uninstall=False)
    def _unlink_reset_property_state(self):
        for prop in self.mapped("property_id"):
            if not (prop.offer_ids - self):
                prop.write({"state": "new"})

    def action_offer_accept(self):
        self.ensure_one()
        if "accepted" in self.property_id.offer_ids.mapped("status"):
            raise UserError(
                self.env._("An offer has already been accepted for this property.")
            )
        self.status = "accepted"
        (self.property_id.offer_ids - self).status = "refuse"
        self.property_id.write(
            {
                "selling_price": self.price,
                "buyer_id": self.partner_id.id,
                "state": "offer_accepted",
            }
        )
        return True

    def action_property_refuse(self):
        self.status = "refuse"
        return True
