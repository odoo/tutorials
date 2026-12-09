from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Real Estate Property Tags'
    _order = "name"

    name = fields.Char(string="Property Tag", required=True)
    color = fields.Integer()

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property tag must be unique"
    )
