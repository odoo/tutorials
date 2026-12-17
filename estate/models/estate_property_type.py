from odoo import fields, models

class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = 'Additional infos the the Estate Property Model'

    name = fields.Char(required=True)

# CHAPTER 10 -------------------------------------------------------------------

    _check_name_is_unique = models.Constraint(
        'UNIQUE(name)',
        'The Type must be unique, use another name!',
    )