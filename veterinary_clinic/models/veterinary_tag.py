from odoo import fields, models


class VeterinaryTag(models.Model):
    _name = "veterinary.tag"
    _description = "Veterinary Tag"
    _order = "name"

    name = fields.Char(required=True)
    color = fields.Integer()

    # region constraints
    _check_unique_name = models.Constraint(
        "UNIQUE(name)", "The name of a tag must be unique."
    )
    # endregion
