from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Estate Property Tags'
    _order = 'name asc'

    name = fields.Char(required=True)
    color = fields.Integer()

    _check_unique_tag_name = models.Constraint(
        'UNIQUE(name)',
        'The name must be unique',
    )
