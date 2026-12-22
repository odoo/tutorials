from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Real Estate Property type"
    _order = "sequence, name"

    name = fields.Char(required=True)
    property_ids = fields.One2many("estate.property", "property_type_id", string="Properties")

    _check_name = models.Constraint("UNIQUE(name)", "The property type name must be unique.")

    sequence = fields.Integer(default=10)
