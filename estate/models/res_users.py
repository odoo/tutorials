from odoo import fields, models


class ResUser(models.Model):
    _name = "res.users"
    _description = "user"
    _inherit = "res.users"

    property_ids = fields.One2many(
        comodel_name="estate.property",
        inverse_name="salesperson_id",
        string="Properties",
        domain=[("state", "=", "new")]
    )

    
