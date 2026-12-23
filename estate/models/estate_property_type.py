from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"
    _order = "sequence, name"

    name = fields.Char(required=True)
    property_ids = fields.One2many(
        comodel_name="estate.property", inverse_name="property_type_id")
    number_of_properties = fields.Integer(
        compute="_compute_number_of_properties")
    _check_name = models.Constraint(
        'unique(name)', 'Property type name must be unique.')
    sequence = fields.Integer('Sequence', default=2,
                              help="Used to order property types.")
    offer_ids = fields.One2many(
        comodel_name="estate.property.offer", inverse_name="property_type_id")
    offer_count = fields.Integer(compute="_compute_offer_count")

    @api.depends("property_ids")
    def _compute_number_of_properties(self):
        for record in self:
            record.number_of_properties = len(record.property_ids)

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)
