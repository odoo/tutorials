from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused'),
    ], copy=False)
    partner_id = fields.Many2one('res.partner', string='Partner', required=True)
    property_id = fields.Many2one('estate.property', string='Property', required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(compute='_compute_date_deadline', store=True, inverse='_inverse_date_deadline')

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            base_date = (
                record.create_date.date() if record.create_date else fields.Date.today()
            )
            record.date_deadline = base_date + relativedelta(days=record.validity or 0)

    @api.onchange("date_deadline")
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
                msg = "An offer has already been accepted for this property."
                raise UserError(msg)
            record.status = "accepted"
            record.property_id.selling_price = record.price
            record.property_id.buyer_id = record.partner_id
            record.property_id.state = "offer_accepted"
        return True

    def action_refuse(self):
        for record in self:
            was_accepted = record.status == "accepted"
            record.status = "refused"

            if was_accepted:
                record.property_id.selling_price = 0.0
                record.property_id.buyer_id = False
                other_offers = record.property_id.offer_ids.filtered(lambda o: o.status != "refused")
                record.property_id.state = "offer_received" if other_offers else "new"
        return True

    _check_strictly_positive_price = models.Constraint(
    'CHECK(price > 0)',
    'The price of an offer should be a strictly positive value.',
    )
