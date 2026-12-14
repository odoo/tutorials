from odoo import api, fields, models


class EstateProperty(models.Model):
    _name = 'estate.property'
    _inherit = ['estate.property', 'website.published.mixin']

    image_url = fields.Char(string="Image Url")

    @api.depends_context('lang')
    def _compute_website_url(self):
        for record in self:
            record.website_url = f'property/{record.id}'
