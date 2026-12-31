from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(
        copy=False, readonly=True, selection=[('accepted', "Accepted"), ('refused', "Refused")]
    )
    partner_id = fields.Many2one(comodel_name="res.partner", required=True)
    property_id = fields.Many2one(
        comodel_name="estate.property", required=True, ondelete="cascade")
    validity = fields.Integer(default=7, string="Validity (days)")
    date_deadline = fields.Date(
        compute="_compute_date_deadline", inverse="_inverse_date_deadline")
    _check_price = models.Constraint(
        'CHECK(price > 0)', 'Offer price must be strictly positive.')
    property_type_id = fields.Many2one(
        related='property_id.property_type_id', store=True)

    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for offer in self:
            if offer.create_date:
                offer.date_deadline = fields.Date.add(
                    offer.create_date, days=offer.validity)
            else:
                offer.date_deadline = fields.Date.add(
                    fields.Date.today(), days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self:
            if offer.create_date:
                offer.validity = (offer.date_deadline -
                                  offer.create_date.date()).days
            else:
                offer.validity = (offer.date_deadline -
                                  fields.Date.today()).days

    def action_accepted(self):
        for offer in self:
            offer.status = 'accepted'
            offer.property_id.state = 'offer_accepted'
            other_offers = offer.property_id.offer_ids - offer
            other_offers.write({'status': 'refused'})
            offer.property_id.selling_price = offer.price
            offer.property_id.buyer_id = offer.partner_id

    def action_refused(self):
        for offer in self:
            offer.status = 'refused'

    # if any offer is created, the property state should be changed to "offer_received".
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property = self.env['estate.property'].browse(
                vals.get('property_id'))
        if property.offer_ids:
            highest_offer = max(property.offer_ids.mapped("price"))

            if vals.get('price', 0) < highest_offer:
                raise ValidationError(
                    "The offer amount must be higher than the existing offer")
        offer = super().create(vals_list)

        property = offer.property_id
        if property.state == 'new':
            property.write({'state': 'offer_received'})

        return offer
