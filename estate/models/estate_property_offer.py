from odoo import fields, models

STATUSES = [
    ("accepted", "Accepted"),
    ("refused", "Refused"),
]


class EstatePropertyOffer(models.Model):
    _name = "estate_property_offer"
    _description = "An offer made on a property"

    price = fields.Float()
    status = fields.Selection(STATUSES, copy=False)
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate_property", required=True)
