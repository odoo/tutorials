from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Additional infos for the Estate Property"
    _order = "sequence, name"

    name = fields.Char(required=True)

    _check_name_is_unique = models.Constraint(
        "UNIQUE(name)",
        "The Type must be unique, use another name!",
    )

    property_ids = fields.One2many("estate.property", "property_type_id")

    sequence = fields.Integer(default=1)

    offer_ids = fields.One2many("estate.property.offer", "property_type_id")
    offer_count = fields.Integer(compute="_compute_offer_count", string="Offers")

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
