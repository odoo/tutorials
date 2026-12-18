from odoo import fields, models


class PropertyTag(models.Model):
    _name = "estate.property.tag"
    _order = "name"

    name = fields.Char()
    color = fields.Integer()

    _name_uniq = models.Constraint(
        "UNIQUE(name)", "Another Tag already exists with the same name."
    )
