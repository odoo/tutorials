from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        string="Property Type",
        store=True,
    )

    _price_positive = models.Constraint(
        "CHECK(price > 0)",
        "The offer price must be strictly positive.",
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            base_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = fields.Date.add(base_date, days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            base_date = record.create_date.date() if record.create_date else fields.Date.today()
            if record.date_deadline:
                record.validity = (record.date_deadline - base_date).days

    @api.onchange("price", "partner_id")
    def _onchange_price(self):
        if not self.partner_id:
            return  
        if self.price <= 0:
            raise ValidationError("The offer price must be strictly positive.")
        expected = self.property_id.expected_price
        if expected and self.price < 0.9 * expected:
            raise ValidationError("The offer price cannot be below 90% of the expected price.")

    @api.model_create_multi
    def create(self, vals_list):
        offers = super().create(vals_list)
        offers.mapped("property_id")._sync_offer_state()
        return offers

    def unlink(self):
        properties = self.mapped("property_id")
        accepted_offers = self.filtered(lambda o: o.status == "accepted")
        res = super().unlink()
        for prop in accepted_offers.mapped("property_id"):
            if not prop.offer_ids.filtered(lambda o: o.status == "accepted"):
                prop.selling_price = 0.0
                prop.partner_id = False
        properties._sync_offer_state()
        return res

    def action_accept(self):
        for record in self:
            if record.property_id.offer_ids.filtered(lambda o: o.id != record.id and o.status == "accepted"):
                raise UserError("Only one offer can be accepted for a given property.")
            record.status = "accepted"
            record.property_id.selling_price = record.price
            record.property_id.partner_id = record.partner_id
            record.property_id._sync_offer_state()
        return True

    def action_refuse(self):
        for record in self:
            was_accepted = record.status == "accepted"
            record.status = "refused"
            if was_accepted and not record.property_id.offer_ids.filtered(lambda o: o.status == "accepted"):
                record.property_id.selling_price = 0.0
                record.property_id.partner_id = False
            record.property_id._sync_offer_state()
        return True
