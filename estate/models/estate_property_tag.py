from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Real Estate Property Tag"
    _order = "name"

    name = fields.Char(
        required=True,
    )

    color = fields.Integer(
        string="Color Index",
    )

    _check_unique = models.Constraint(
        "UNIQUE(name)",
        "Tag name must be unique",
    )
