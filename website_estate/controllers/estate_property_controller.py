from odoo import http
from odoo.http import request, Controller


class EstateProperties(http.Controller):

    @http.route('/properties/data', type='jsonrpc', auth='user', website=True)
    def properties_data(self):
        properties = request.env['estate.property'].search([])

        return [{
            'id': prop.id,
            'name': prop.name,
            'description': prop.description,
        } for prop in properties]

    @http.route('/properties', type='http', auth='public', website=True)
    def property_page(self):
        properties = request.env['estate.property'].sudo().search([
            ('is_published', '=', True),
            ('state', 'in', ('new', 'offer_received')),
        ])

        return request.render('website_estate.property_page', {
            'properties': properties,
        })

    @http.route('/property/<model("estate.property"):estate>', type='http', auth='user', website=True)
    def property_detail(self, estate, **kwargs):
        # property = request.env['estate.property'].sudo().browse(property_id)

        property = request.env['estate.property'].sudo().search([('id', '=', estate.id)])

        if not property.exists():
            return request.not_found()

        return request.render('website_estate.property_single', {
            'property': property,
        })

    @http.route('/property/offer/<model("estate.property"):estate>', type='http', auth='user', website=True)
    def property_offer(self, estate, **kwargs):
        property = request.env['estate.property'].sudo().browse(estate.id)
        return request.render('website_estate.property_offer', {
            'property': property
        })

    @http.route('/property/offer/<model("estate.property"):estate>/submit', type='http', auth='user',
                methods=['POST'], website=True)
    def submit_offer(self, estate, **post):

        property_id = int(post.get('property_id'))
        price = float(post.get('price'))
        partner_name = post.get('partner_name')
        email = post.get('email')
        validity = int(post.get('validity', 7))

        property_record = request.env['estate.property'].sudo().search([('id', '=', estate.id)])
        if not property_record:
            return request.render(
                'website_estate.property_offer',
                {
                    'property': property_record,
                    'error': 'Oops! No property with this id.',
                }
            )

        if price <= property_record.best_price:
            return request.render(
                'website_estate.property_offer',
                {
                    'property': property_record,
                    'error': 'Your offer must be higher than the current best offer.',
                }
            )

        partner = request.env['res.partner'].sudo().search(
            [('email', '=', email)], limit=1
        )

        if partner.id:
            for offer in property_record.offer_ids:
                if offer.partner_id.id == partner.id:
                    return request.render('website_estate.property_offer', {
                        'property': property_record,
                        'error': 'You already have this offer.',
                    })

        if not partner:
            partner = request.env['res.partner'].sudo().create({
                'name': partner_name,
                'email': email,
            })

        request.env['estate.property.offer'].sudo().create({
            'price': price,
            'partner_id': partner.id,
            'property_id': property_id,
            'validity': validity,
        })

        return request.redirect('/contactus-thank-you')
