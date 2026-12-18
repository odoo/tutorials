from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Additional infos the the Estate Property Model"
    _order = "name desc"

    name = fields.Char(required=True)

    # CHAPTER 10 ---------------------------------------------------------------

    _check_name_is_unique = models.Constraint(
        "UNIQUE(name)",
        "A Tag must be unique, use another name!",
    )

    # CHAPTER 11 ---------------------------------------------------------------

    color = fields.Integer(string="Color (decimal)")
