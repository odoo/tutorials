from random import randint

from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Real Estate Property Tags'
    _inherit = ["estate.unique.name.mixin"]

    def _get_default_color(self):
        return randint(1, 11)

    name = fields.Char(string="Property Tag")
    color = fields.Integer(default=_get_default_color)
