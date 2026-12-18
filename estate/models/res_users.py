from odoo import api, fields, models


class Salesperson(models.Model):
    _inherit = "res.users"

    property_ids = fields.One2many(
        "estate.property",
        "salesperson_id",
        string="Assigned Properties",
        domain="['|', ('state', '=', 'new'), ('state','=','offer')]",
    )
