from odoo import api, fields, models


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
        comodel_name="estate.property", required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_date_deadline", inverse="_inverse_date_deadline")
    _check_price = models.Constraint(
        'CHECK(price > 0)', 'Offer price must be strictly positive.')

    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for d in self:
            if d.create_date:
                d.date_deadline = fields.Date.add(
                    d.create_date, days=d.validity)
            else:
                d.date_deadline = fields.Date.add(
                    fields.Date.today(), days=d.validity)

    def _inverse_date_deadline(self):
        for i in self:
            if i.create_date:
                i.validity = (i.date_deadline - i.create_date.date()).days
            else:
                i.validity = (i.date_deadline - fields.Date.today()).days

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
            if offer.status == 'refused':
                return True
            if offer.status == 'accepted':
                offer.property_id.state = 'offer_received'
            offer.status = 'refused'

    # if any offer is created, the property state should be changed to "offer_received".
    @api.model_create_multi
    def create(self, vals_list):
        offers = super().create(vals_list)

        for offer in offers:
            if offer.property_id.state == "new":
                offer.property_id.state = "offer_received"

        return offers
