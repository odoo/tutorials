from odoo import fields, models


class PropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "A tag for a estate property"

    name = fields.Char(string="Name", required=True)
