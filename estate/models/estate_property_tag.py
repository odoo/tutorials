from odoo import api, fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag"
    _order = "name"

    name = fields.Char(required=True)
    property_ids = fields.Many2many(comodel_name="estate.property")
    number_of_properties = fields.Integer(
        compute="_compute_number_of_properties")
    _check_name = models.Constraint('unique(name)', 'Tag name must be unique.')
    color = fields.Integer(default=0)

    @api.depends("property_ids")
    def _compute_number_of_properties(self):
        for record in self:
            record.number_of_properties = len(record.property_ids)
