from odoo import models, fields, api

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

    def _inverse_date_deadline(self):
        for record in self:
                record.validity = (record.date_deadline - record.create_date.date()).days