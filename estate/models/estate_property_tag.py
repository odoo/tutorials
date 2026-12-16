from odoo import fields, models

class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Additional infos the the Estate Property Model'

    name = fields.Char(required=True)