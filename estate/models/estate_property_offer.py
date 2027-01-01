from odoo import fields, models, api
from odoo.exceptions import UserError

class EstatePropertyoffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused')
    ], 
    copy=False)
    partner_id = fields.Many2one('res.partner', string='Partner', required=True)
    property_id = fields.Many2one('estate.property', string='Property', required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(compute='_compute_date_deadline', inverse='_inverse_date_deadline')

    @api.depends('validity', 'create_date')
    def _compute_date_deadline(self):
        for record in self:
            if record.create_date:
                record.date_deadline = fields.Date.add(record.create_date, days=record.validity)
            else:
                record.date_deadline = fields.Date.add(fields.Date.today(), days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            if record.create_date and record.date_deadline:
                record.validity = (record.date_deadline - record.create_date.date()).days
            elif record.date_deadline:
                record.validity = (record.date_deadline - fields.Date.today()).days
            else:
                record.validity = 0

    def accept_offer(self):
        for record in self:
            if record.property_id.state == 'sold':
                raise UserError("Cannot accept offer for a sold property.")
            record.status = 'accepted'
            record.property_id.selling_price = record.price
            record.property_id.partner_id = record.partner_id
            record.property_id.state = 'offer_accepted'

    def refuse_offer(self):
        for record in self:
            if record.property_id.state == 'sold':
                raise UserError("Cannot refuse offer for a sold property.")
            record.status = 'refused'
            if record.property_id.state == 'offer_accepted':
                record.property_id.selling_price = 0.0
                record.property_id.partner_id = False
                record.property_id.state = 'offer_received'