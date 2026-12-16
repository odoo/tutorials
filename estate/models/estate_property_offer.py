from odoo import models, fields, api, exceptions
from odoo.tools.float_utils import float_compare

class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Estate Property Offer'

    price = fields.Float(string='Price')
    status = fields.Selection(
        string='Status',
        selection=[('accepted', 'Accepted'), ('refused', 'Refused')], 
        copy=False
    )
    validity = fields.Integer(string='Validity (days)', default=7)
    date_deadline = fields.Date(string='Deadline', compute='_compute_date_deadline', inverse='_inverse_date_deadline')

    partner_id = fields.Many2one('res.partner', string='Parner', required=True)
    property_id = fields.Many2one('estate.property', string='Property', required=True)

    @api.depends('validity')
    def _compute_date_deadline(self):
        for record in self:
                base_date = fields.Date.context_today(record, record.create_date)
                record.date_deadline = fields.Date.add(base_date, days=record.validity)

    @api.constrains('status')
    def _check_price_compared_to_expected(self):
        for record in self:
            if record.status == 'accepted' and float_compare(record.price, record.property_id.expected_price * 0.9, 2) == -1:
                raise exceptions.ValidationError('The selling price must be at least 90% of the expected price.')

    def _inverse_date_deadline(self):
        for record in self:
                record.validity = (record.date_deadline - record.create_date.date()).days

    def action_accept(self):
        self.ensure_one()
        if self.property_id.buyer_id:
             raise exceptions.UserError('It\'s not possible to accept more than 1 offer')
        self.status = 'accepted'
        self.property_id.buyer_id = self.partner_id
        self.property_id.selling_price = self.price
        return True

    def action_refuse(self):
        self.ensure_one()
        if self.status == 'accepted':
            self.property_id.buyer_id = False
            self.property_id.selling_price = False
        self.status = 'refused'
        return True

    def unlink(self):
        for record in self:
            if record.status == 'accepted':
                raise exceptions.UserError('It\'s not possible to delete an accepted offer')
        return super().unlink()