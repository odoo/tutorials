from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = 'Real Estate Property Types'
    _order = "sequence, name"

    name = fields.Char(string="Property Type", required=True)
    sequence = fields.Integer(
        default=1,
        help="Used to order types"
    )
    property_ids = fields.One2many(
        comodel_name="estate.property",
        inverse_name="property_type_id"
    )
    offer_ids = fields.One2many(
        comodel_name="estate.property.offer",
        inverse_name="property_type_id"
    )
    offer_count = fields.Integer(
        compute="_compute_offer_count"
    )

    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "Property type must be unique"
    )

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
