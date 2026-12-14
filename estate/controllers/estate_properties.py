from odoo import http
from odoo.http import request


class EstateProperties(http.Controller):
    @http.route('/properties/data', type='jsonrpc', auth='public', website=True)
    def properties_data(self):
        properties = request.env['estate.property'].sudo().search([])

        return properties.read([
            'name',
            'description',
            'expected_price',
        ])

    @http.route('/properties/view', type='http', auth='public', website=True)
    def properties(self):
        return request.render('estate.property_page')
