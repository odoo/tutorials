from odoo import fields, models


class EstatePropertyEvent(models.Model):
    _description = "Real Estate Property Events"
    _inherit = 'event.event'

    property_id = fields.Many2one('estate.property')
