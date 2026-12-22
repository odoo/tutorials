from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Estate Offers'
    _order = 'price desc'

    price = fields.Float()
    status = fields.Selection(
        selection=[('yes', 'Accepted'), ('no', 'Refused')],
        copy=False,
        required=False)
    partner_id = fields.Many2one('res.partner', required=True)
    property_id = fields.Many2one('estate.property', required=True)

    validity = fields.Integer('Validity (days)', default=7, readonly=False)
    date_deadline = fields.Date('Deadline', compute='_compute_deadline', inverse='_inverse_deadline', readonly=False, store=True)

    property_type_id = fields.Many2one(related='property_id.property_type_id', store=True)

    _check_offer_price = models.Constraint(
        'CHECK(price > 0)',
        'The offer price must be strictly positive',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('property_id'):
                property = self.env['estate.property'].browse(vals['property_id'])
                if property.state not in {'new', 'offer_received'}:
                    err = 'Can\'t create offer on sold property.'
                    raise UserError(err)
                if (property.property_offer_ids and vals.get('price') <= max(offer.price for offer in property.property_offer_ids)):
                    err = 'Offer amount must be higher than the currently highest offer.'
                    raise UserError(err)
                property.state = 'offer_received'
        return super().create(vals_list)

    @api.depends('validity', 'date_deadline')
    def _compute_deadline(self):
        for offer in self:
            date = offer.create_date if offer.create_date else fields.Date.today()
            offer.date_deadline = fields.Date.add(date, days=+offer.validity)

    @api.onchange('date_deadline')
    def _inverse_deadline(self):
        for offer in self:
            date = offer.create_date if offer.create_date else fields.Date.today()
            offer.validity = relativedelta(offer.date_deadline, date).days

    def action_accept_offer(self):
        if self.property_id.state in {'sold', 'cancelled'}:
            err = 'Cannot accept offer when property listing is sold or cancelled.'
            raise UserError(err)

        self.property_id.selling_price = self.price
        self.status = 'yes'
        self.property_id.buyer_id = self.partner_id
        self.property_id.state = 'offer_accepted'

    def action_refuse_offer(self):
        self.status = 'no'
