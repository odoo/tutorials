from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property_type"
    _description = "Estate Property types"

    name = fields.Char("Name", required=True)

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property type name should be unique",
    )


class EstateTags(models.Model):
    _name = "estate.property_tags"
    _description = "Estate property tags"

    name = fields.Char("Name", required=True)

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property tag name should be unique",
    )
