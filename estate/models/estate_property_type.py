from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = 'Estate Property Type'
    _order = 'name'

    _unique_name = models.Constraint(
        'UNIQUE(name)',
        'The name must be unique.',
    )

    name = fields.Char(required=True)
    property_ids = fields.One2many('estate.property', 'property_type_id', string='Properties')
    sequence = fields.Integer('Sequence', default=1, help='Used to order types. Lower is better.')

    offer_ids = fields.One2many('estate.property.offer', 'property_type_id', string='Offer(s)')
    offer_counts = fields.Integer(compute='_compute_offer_counts', string='Offer(s) count')

    @api.depends('offer_ids')
    def _compute_offer_counts(self):
        for record in self:
            record.offer_counts = len(record.offer_ids)
