from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate_property_type"
    _description = "The type a property can take, like a house, manor, villa,..."

    name = fields.Char(required=True)
