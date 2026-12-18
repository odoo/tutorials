from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Property Tags"
    _order = "name"

    name = fields.Char(required=True)
    color = fields.Integer()

    _unique_property_tag_name = models.Constraint(
        'UNIQUE(name)',
        'Tag name must be unique !'
    )
