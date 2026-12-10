from odoo import models, fields


class EstatePropertyTagModel(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag Model"
    _order = 'name'

    name = fields.Char(required=True)
    color = fields.Integer(default=2)

    _check_name = models.Constraint(
        'UNIQUE(name)',
        'The Property Tag name must be Unique!'
    )
