from odoo import fields, models


class ResUsers(models.Model):
    _inherit = ["res.users"]
    _name = "res.users"
    _description = "inheritance of res.users for the estate module"

    property_ids = fields.One2many("estate.property", "salesperson_id")
