from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Property Types"
    _order = "sequence,name"

    name = fields.Char(required=True)
    sequence = fields.Integer()
    property_ids = fields.One2many(
        "estate.property", "property_type_id", "Properties")
    offer_ids = fields.One2many(
        "estate.property.offer", "property_type_id", "Offers")
    offer_count = fields.Integer(compute="_compute_offer_count")

    _unique_property_type_name = models.Constraint(
        'UNIQUE(name)',
        'Type name must be unique !'
    )

    # Compute Method
    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
