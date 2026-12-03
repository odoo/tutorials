from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Property Type"
    _order = "sequence, name desc"

    name = fields.Char(string="Type", required=True)
    sequence = fields.Integer(default=1)

    property_ids = fields.One2many("estate.property", "property_type_id")
    offer_ids = fields.One2many("estate.property.offer", "property_type_id")

    offer_count = fields.Integer(compute="_compute_count_offer")

    _unique_type_name = models.Constraint("UNIQUE(name)", "Type name must be unique.")

    @api.depends("offer_ids")
    def _compute_count_offer(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
