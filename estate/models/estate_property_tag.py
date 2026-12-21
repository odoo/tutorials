from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Descritive adjectives for Estate Property Model"
    _order = "name desc"

    name = fields.Char(required=True)

    _check_name_is_unique = models.Constraint(
        "UNIQUE(name)",
        "A Tag must be unique, use another name!",
    )

    color = fields.Integer(string="Color (decimal)")
