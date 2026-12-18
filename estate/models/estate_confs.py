from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property_type"
    _description = "Estate Property types"
    _order = "sequence, name"

    name = fields.Char("Name", required=True)
    property_ids = fields.One2many(
        "estate.property",
        "property_type",
    )
    sequence = fields.Integer(
        "Sequence",
        default=1,
        help="Used to order property types.",
    )
    offer_ids = fields.One2many(
        "estate.property.offer",
        "property_type_id",
        string="Offers",
    )

    offer_count = fields.Integer(
        string="# offers",
        compute="_compute_offer_counts",
    )
    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property type name should be unique",
    )

    @api.depends("offer_ids")
    def _compute_offer_counts(self):
        for record in self:
            record.offer_count = len(record.offer_ids)


class EstateTags(models.Model):
    _name = "estate.property_tags"
    _description = "Estate property tags"
    _order = "name"

    name = fields.Char("Name", required=True)
    color = fields.Integer("Color")

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property tag name should be unique",
    )
