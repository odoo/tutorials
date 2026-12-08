from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = 'Real Estate Property Types'
    _order = "sequence, name"

    name = fields.Char(string="Property Type", required=True)
    sequence = fields.Integer(
        default=1,
        help="Used to order types"
    )

    _unique_name = models.Constraint(
        "UNIQUE(name)"
    )

    property_ids = fields.One2many("estate.property", "property_type")
