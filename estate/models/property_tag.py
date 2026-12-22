from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _order = "name"
    _description = "Property Tag"

    name = fields.Char()
    color = fields.Integer()

    _name_uniq = models.Constraint(
        "UNIQUE(name)", "Another Tag already exists with the same name."
    )
