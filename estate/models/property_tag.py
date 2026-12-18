from odoo import fields, models


class PropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "A tag for a estate property"
    _order = "name"

    # Fields
    name = fields.Char(string="Name", required=True)
    color = fields.Integer(string="Color")

    # Constraints
    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "A property tag name must be unique",
    )
