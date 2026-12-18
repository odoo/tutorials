from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "The taaaaaaaaaaag"
    _unique_name = models.Constraint("UNIQUE(name)", "The name must be unique")

    name = fields.Char("Tag", required=True)
