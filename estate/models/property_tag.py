from odoo import fields, models


class PropertyTag(models.Model):
    _name = "estate.property.tag"

    name = fields.Char()
