from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _order = "name"
    _description = "This models the type of properties modeled by estate.property model"

    name = fields.Char(required=True)

    property_ids = fields.One2many(
        "estate.property", "property_type_id", string="Property"
    )
    sequence = fields.Integer("Sequence", default=1)

    offer_ids = fields.One2many(
        "estate.property.offer", "property_type_id", string="Offers"
    )

    offer_count = fields.Integer(
        default=0, compute="_compute_count", string="Offer Count"
    )

    _name_check = models.Constraint(
        "UNIQUE(name)", "Another Property Tag already exist with the same name."
    )

    @api.depends("offer_ids")
    def _compute_count(self):
        for rec in self:
            rec.offer_count = len(rec.offer_ids)
