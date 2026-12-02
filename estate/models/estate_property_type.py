from odoo import models, fields


class EstatePropertyTypeModel(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type Model"
    _order = 'name'

    name = fields.Char(required=True)
    property_ids = fields.One2many(
        comodel_name='estate.property', inverse_name='property_type_id', string='Properties')
    sequence = fields.Integer(default=1)

    _check_name = models.Constraint(
        'UNIQUE(name)',
        'The Property Type name must be Unique!'
    )
