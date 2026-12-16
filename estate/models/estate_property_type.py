from odoo import fields, models

class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = 'Additional infos the the Estate Property Model'

    name = fields.Char(required=True)