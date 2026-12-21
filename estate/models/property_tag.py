from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _order = "name"
    _description = "This models is a Many2Many tag for the estate.property model"

    name = fields.Char()
    color = fields.Integer()

    _name_uniq = models.Constraint(
        "UNIQUE(name)", "Another Tag already exists with the same name."
    )
