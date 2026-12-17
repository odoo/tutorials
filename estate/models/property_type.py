from odoo import fields, models


class PropertyType(models.Model):
    _name = "estate.property.type"
    _description = "The type of a estate property"

    name = fields.Char(string="Type", required=True)

    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "A property type name must be unique",
    )
