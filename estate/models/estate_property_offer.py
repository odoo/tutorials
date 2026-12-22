from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused'),
    ], copy=False)
    partner_id = fields.Many2one('res.partner', string='Partner', required=True)
    property_id = fields.Many2one('estate.property', string='Property', required=True)
    validity = fields.Integer(default=7)
    property_type_id = fields.Many2one('estate.property.type', related='property_id.property_type_id', string='Property Type', store=True)
    date_deadline = fields.Date(compute='_compute_date_deadline', store=True, inverse='_inverse_date_deadline')

    @api.model_create_multi
    def create(self, vals_list):
        property_ids = {vals["property_id"] for vals in vals_list if vals.get("property_id")}
        properties = {
            property.id: property for property in self.env["estate.property"].browse(property_ids)
        }

        for vals in vals_list:
            property = properties.get(vals.get("property_id"))
            if property:
                if property.state == "sold":
                    raise UserError(
                        self.env._(
                            "You cannot make an offer on a property that is sold.",
                        ),
                    )
                if property.offer_ids:
                    max_offer = max(property.offer_ids.mapped("price"))
                    if vals.get("price", 0) < max_offer:
                        raise UserError(
                            self.env._(
                                "The offer must be higher than %(max_offer).2f.",
                                max_offer=max_offer,
                            ),
                        )
                if property.state == "new":
                    property.state = "offer_received"

        return super().create(vals_list)

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            base_date = (
                record.create_date.date() if record.create_date else fields.Date.today()
            )
            record.date_deadline = base_date + relativedelta(days=record.validity or 0)

    def _inverse_date_deadline(self):
        for record in self:
            if record.date_deadline:
                base_date = (
                    record.create_date.date()
                    if record.create_date
                    else fields.Date.today()
                )
                record.validity = (record.date_deadline - base_date).days
            else:
                record.validity = 0

    def action_accept(self):
        for record in self:
            if "accepted" in record.property_id.offer_ids.mapped("status"):
                raise UserError(self.env._("An offer has already been accepted for this property."))
            record.status = "accepted"
            record.property_id.selling_price = record.price
            record.property_id.buyer_id = record.partner_id
            record.property_id.state = "offer_accepted"

    def action_refuse(self):
        self.status = "refused"

    _check_strictly_positive_price = models.Constraint(
    'CHECK(price > 0)',
    'The price of an offer should be a strictly positive value.',
    )
