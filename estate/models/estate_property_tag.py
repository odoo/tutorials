from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate_property_tag"
    _description = "The taaaaaaaaaaag"

    name = fields.Char("Tag", required=True)
