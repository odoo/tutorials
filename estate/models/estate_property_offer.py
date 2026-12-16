from datetime import timedelta

from odoo import api, fields, models

class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Many2one relation with Estate Property Model'

    price = fields.Float()
    status = fields.Selection(
        string='Offer Status',
        selection=[
            ('accepted', 'Accepted'),
            ('refused', 'Refused'),],
        help='The state of the offer',
        copy=False)

    partner_id = fields.Many2one('res.partner', required=True)
    
    # Needed because of the One2many relation in estate.property
    property_id = fields.Many2one('estate.property', required=True)

    validity = fields.Integer(default=7)
    date_deadline = fields.Date(compute='_compute_deadline', inverse='_inverse_deadline')

    @api.depends('validity', 'create_date')
    def _compute_deadline(self):
        for record in self:
            start_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = start_date + timedelta(days=record.validity)

    def _inverse_deadline(self):
        for record in self:
            record.validity = (record.date_deadline - record.create_date).days