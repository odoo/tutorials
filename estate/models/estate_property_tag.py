from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Estate Property Tag'
    _order = 'name'

    _unique_name = models.Constraint(
        'UNIQUE(name)',
        'The name must be unique.',
    )

    name = fields.Char(required=True)
    color = fields.Integer(string='Color')
