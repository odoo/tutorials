from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Additional infos the the Estate Property Model"
    _order = "sequence, name"

    name = fields.Char(required=True)

    # CHAPTER 10 ---------------------------------------------------------------

    _check_name_is_unique = models.Constraint(
        "UNIQUE(name)",
        "The Type must be unique, use another name!",
    )

    # CHAPTER 11 ---------------------------------------------------------------

    property_ids = fields.One2many("estate.property", "property_type_id")

    # CHAPTER 11 ---------------------------------------------------------------

    sequence = fields.Integer(default=1)

    offer_ids = fields.One2many("estate.property.offer", "property_type_id")
    offer_count = fields.Integer(compute="_compute_offer_count", string="Offers")

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
