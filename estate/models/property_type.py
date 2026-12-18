from odoo import api, fields, models


class PropertyType(models.Model):
    _name = "estate.property.type"
    _description = "The type of a estate property"
    _order = "sequence, name"

    # Fields
    name = fields.Char(string="Type", required=True)
    property_ids = fields.One2many("estate.property", "property_type_id")
    sequence = fields.Integer("Sequence", default=1, help="Used to order properties")
    offer_ids = fields.One2many("estate.property.offer", "property_type_id")
    offer_count = fields.Integer(compute="_compute_offer_count")

    # Constraints
    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "A property type name must be unique",
    )

    # Computed Fields
    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
