from odoo import http
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.tools.float_utils import float_compare
from odoo.tools.mail import email_normalize


class EstateController(http.Controller):
    @http.route(
        ['/properties'],
        type="http",
        auth="public",
        website=True,
    )
    def property_list(self, search=""):

        domain = [
            ('state', "in", ('offer_received', 'new')),
            ('is_published', '=', True),
        ]
        if search:
            domain.append(('name', 'ilike', search))

        properties = request.env['estate.property'].sudo().search(domain)

        return request.render("website_estate.index", {'properties': properties})

    @http.route(
        ['/properties/<model("estate.property"):estate>'],
        type='http',
        auth="public",
        website=True,
    )
    def property_detail(self, estate, **post):
        offers = (
            request.env['estate.property.offer']
            .sudo()
            .search([('property_id', '=', estate.id)])
        )
        return request.render(
            "website_estate.estate_description",
            {'values': estate, 'offers': offers, 'success': post.get('success')},
        )

    @http.route(
        ['/properties/<model("estate.property"):estate>/offer'],
        type='http',
        auth="public",
        website=True,
    )
    def offer_form(self, estate, **post):
        offers = (
            request.env['estate.property.offer']
            .sudo()
            .search([('property_id', '=', estate.id)])
        )

        minimum_offer = max(1, estate.expected_price * 0.9)

        if offers:
            minimum_offer = max(offers.mapped('price'))

        return request.render(
            "website_estate.estate_offers",
            {
                'values': estate,
                'offers': offers,
                'error': post.get('error'),
                'minimum_offer': minimum_offer,
            },
        )

    @http.route(
        ['/properties/<model("estate.property"):estate>/offer/confirm'],
        type='http',
        auth="public",
        website=True,
        methods=['POST'],
    )
    def submit_offer(self, estate, **post):
        offer_form_url = f'/properties/{estate.id}/offer'

        # get fields
        name = post.get('name')
        phone = post.get('phone')
        email = email_normalize(post.get('email'))

        # check if they exist
        if not name or not phone:
            return request.redirect(f'{offer_form_url}?error=invalid_contact')
        if not email:
            return request.redirect(f'{offer_form_url}?error=invalid_email')
        try:
            price = float(post.get('amount', ''))
        except (TypeError, ValueError):
            return request.redirect(f'{offer_form_url}?error=invalid_amount')

        # check amount less than 0, greater than selling price, greater than existing offer
        if price < 1:
            return request.redirect(f'{offer_form_url}?error=invalid_amount')
        if float_compare(price, estate.expected_price * 0.9, 2) == -1:
            return request.redirect(f'{offer_form_url}?error=below_minimum')
        offers = (
            request.env['estate.property.offer']
            .sudo()
            .search([('property_id', '=', estate.id)])
        )
        if price < max(offers.mapped('price'), default=0.0):
            return request.redirect(f'{offer_form_url}?error=offer_too_low')

        # search for partner and check pending offers
        partner = (
            request.env['res.partner']
            .sudo()
            .search([('email', '=ilike', email)], limit=1)
        )
        if partner and request.env['estate.property.offer'].sudo().search_count(
            [
                ('property_id', '=', estate.id),
                ('partner_id', '=', partner.id),
                ('status', '=', False),
            ]
        ):
            return request.redirect(f'{offer_form_url}?error=offer_pending')

        # partner does not exist, create one
        if not partner:
            partner = (
                request.env['res.partner']
                .sudo()
                .create(
                    {
                        'name': name,
                        'email': email,
                        'phone': phone,
                    }
                )
            )

        # finally create offer
        try:
            request.env['estate.property.offer'].sudo().create(
                {
                    'price': price,
                    'partner_id': partner.id,
                    'property_id': estate.id,
                }
            )
        except ValidationError:
            return request.redirect(f'{offer_form_url}?error=offer_too_low')

        return request.redirect(f'/properties/{estate.id}?success=True')
