from odoo import fields, models


class EstatePropertyOffer(models.Model):
    _inherit = 'estate.property.offer'

    available_attendee_ids = fields.Many2many(
        related='property_id.attendee_ids',
        readonly=True,
    )
