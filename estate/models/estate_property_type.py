from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property types"
    _order = "sequence, name"

    name = fields.Char("Name", required=True)
    sequence = fields.Integer(
        "Sequence",
        default=1,
        help="Used to order property types.",
    )

    offer_count = fields.Integer(
        string="# offers",
        compute="_compute_offer_counts",
    )

    property_ids = fields.One2many(
        "estate.property",
        "property_type_id",
    )

    offer_ids = fields.One2many(
        "estate.property.offer",
        "property_type_id",
        string="Offers",
    )

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property type name should be unique",
    )

    @api.depends("offer_ids")
    def _compute_offer_counts(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
