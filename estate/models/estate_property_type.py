from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"

    name = fields.Char(required=True)

    _check_unique_property_name = models.Constraint(
    'UNIQUE(name)',
    'The name of a property should be unique.',
    )
