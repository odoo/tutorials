from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property_type"
    _description = "Estate Property types"

    name = fields.Char("Name", required=True)


class EstateTags(models.Model):
    _name = "estate.property_tags"
    _description = "Estate property tags"

    name = fields.Char("Name", required=True)
