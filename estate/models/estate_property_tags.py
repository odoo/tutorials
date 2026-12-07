from odoo import api, fields, models


class EstatePropertyTags(models.Model):
    _name = "estate.property.tags"
    _description = "Estate Property Tags"

    name = fields.Char(required=True)
    property_ids = fields.Many2many(comodel_name="estate.property")
    number_of_properties = fields.Integer(
        compute="_compute_number_of_properties")
    _check_name = models.Constraint('unique(name)', 'Tag name must be unique.')

    @api.depends("property_ids")
    def _compute_number_of_properties(self):
        for rec in self:
            rec.number_of_properties = len(rec.property_ids)
