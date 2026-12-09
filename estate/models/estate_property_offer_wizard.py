from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOfferWizard(models.TransientModel):
    _name = 'estate.property.offer.wizard'
    _description = 'for creating bulk offers'

    price = fields.Float(string='Price')
    property_type_id = fields.Many2one('estate.property.type', string='Property Type')
    partner_id = fields.Many2one('res.partner', string='Partner')

    _check_price = models.Constraint(
        'CHECK(price > 0)',
        'The price of property offer must be strictly positive',
    )

    def action_create_offers_by_types(self):
        # property_ids = self.env.context.get('active_ids')
        properties = self.env['estate.property'].search([
            ('property_type_id', '=', self.property_type_id.id)
        ])

        self.env['estate.property.offer'].create([{
            'price': self.price,
            'partner_id': self.partner_id.id,
            'property_id': property.id

        }
            for property in properties
        ])

        action = self.env.ref(
            'estate.action_offer_mail_compose'
        ).read()[0]

        action['context'] = {
            **self.env.context,
            'default_partner_ids': self.partner_id.ids,
            'default_subject': 'regarding creating new offer',
        }

        return action
