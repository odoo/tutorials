from odoo import api, fields, models


class EstateProperty(models.Model):
    _name = "estate.property"
    _inherit = ["estate.property", "website.published.mixin"]

    image_estate = fields.Image("Property Image", max_width=1920, max_height=1920)

    @api.depends("name")
    def _compute_website_url(self):
        super()._compute_website_url()
        for property in self:
            if property.id:
                property.website_url = "/properties/%s" % self.env["ir.http"]._slug(property)
