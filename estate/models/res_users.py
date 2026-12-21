from odoo import fields, models


class ResUsers(models.Model):
    _name = "res.users"
    _description = "inheritance of res.users for the estate module"
    _inherit = ["res.users"]

    property_ids = fields.One2many("estate.property", "salesperson_id")
