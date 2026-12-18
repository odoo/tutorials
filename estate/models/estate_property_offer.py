from odoo import api, exceptions, fields, models
from odoo.tools.float_utils import float_compare


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Estate Property Offer'
    _order = 'price desc'

    price = fields.Float(string='Price')
    status = fields.Selection(
        string='Status',
        selection=[('accepted', 'Accepted'), ('refused', 'Refused')],
        copy=False,
    )
    validity = fields.Integer(string='Validity (days)', default=7)
    date_deadline = fields.Date(string='Deadline', compute='_compute_date_deadline', inverse='_inverse_date_deadline')

    partner_id = fields.Many2one('res.partner', string='Parner', required=True)
    property_id = fields.Many2one('estate.property', string='Property', required=True)
    property_type_id = fields.Many2one(related="property_id.property_type_id", store=True, depends=['property_id'])

    @api.depends('validity')
    def _compute_date_deadline(self):
        for record in self:
            base_date = fields.Date.context_today(record, record.create_date)
            record.date_deadline = fields.Date.add(base_date, days=record.validity)

    @api.constrains('status')
    def _check_price_compared_to_expected(self):
        for record in self:
            if record.status == 'accepted' and float_compare(record.price, record.property_id.expected_price * 0.9, 2) == -1:
                msg = 'The selling price must be at least 90% of the expected price.'
                raise exceptions.ValidationError(msg)

    @api.ondelete(at_uninstall=False)
    def _on_delete(self):
        for record in self:
            if len(record.property_id.offer_ids) <= 1:
                record.property_id.state = 'new'

            if record.status == 'accepted':
                msg = 'It\'s not possible to delete an accepted offer'
                raise exceptions.UserError(msg)

    @api.model_create_multi
    def create(self, vals_list):
        for val in vals_list:
            property = self.env['estate.property'].browse(val['property_id'])
            property.state = 'offer_received'
            if any(filter(lambda offer: offer.price > val['price'], property.offer_ids)):
                msg = 'It\'s not possible to create an offer with a price lower than other existing offer.'
                raise exceptions.ValidationError(msg)

        return super().create(vals_list)

    def _inverse_date_deadline(self):
        for record in self:
            record.validity = (record.date_deadline - record.create_date.date()).days

    def action_accept(self):
        self.ensure_one()
        if self.property_id.buyer_id:
            msg = 'It\'s not possible to accept more than 1 offer'
            raise exceptions.UserError(msg)
        self.status = 'accepted'
        self.property_id.buyer_id = self.partner_id
        self.property_id.selling_price = self.price
        self.property_id.state = 'offer_accepted'
        return True

    def action_refuse(self):
        self.ensure_one()
        if self.status == 'accepted':
            self.property_id.buyer_id = False
            self.property_id.selling_price = False
            self.property_id.state = 'offer_received'
        self.status = 'refused'
        return True
