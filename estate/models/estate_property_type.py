from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"

    name = fields.Char(required=True)
    property_ids = fields.One2many(
        comodel_name="estate.property", inverse_name="property_type_id")
    number_of_properties = fields.Integer(
        compute="_compute_number_of_properties")
    _check_name = models.Constraint(
        'unique(name)', 'Property type name must be unique.')

    @api.depends("property_ids")
    def _compute_number_of_properties(self):
        for record in self:
            record.number_of_properties = len(record.property_ids)
