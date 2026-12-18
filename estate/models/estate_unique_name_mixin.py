from odoo import fields, models


class EstateUniqueNameMixin(models.AbstractModel):
    _name = "estate.unique.name.mixin"
    _description = "Real Estate Unique Name Mixin"
    _order = "name"

    name = fields.Char(required=True)

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Name must be unique"
    )
