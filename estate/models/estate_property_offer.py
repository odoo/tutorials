from odoo import api, models, fields
from odoo.exceptions import UserError


class EstatePropertyOfferModel(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer Model"
    _order = 'price desc'

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ('accepted', 'Accepted'),
            ('refused', 'Refused')
        ],
        copy=False
    )
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(compute="_compute_deadline",
                                inverse="_compute_validity_from_deadline")
    partner_id = fields.Many2one(comodel_name='res.partner', required=True)
    property_id = fields.Many2one(
        comodel_name='estate.property', required=True)
    property_type_id = fields.Many2one(related="property_id.property_type_id",
                                        store=True)

    _check_price = models.Constraint(
        'CHECK(price > 0)',
        'The Price must be strictly positive!'
    )

    @api.depends('validity')
    def _compute_deadline(self):
        for record in self:
            create_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = fields.Date.add(create_date, days=record.validity)

    def _compute_validity_from_deadline(self):
        for record in self:
            create_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.validity = (record.date_deadline - create_date).days

    @api.model
    def create(self, vals_list):
        for vals in vals_list:
            offer_property = self.env['estate.property'].browse(vals['property_id'])

            max_offer_price = max(offer_property.offer_ids.mapped(lambda offer: offer.price), default=0)
            if vals['price'] <= max_offer_price:
                raise UserError("The price must be greater than %s!" % max_offer_price)

            offer_property.status = 'offer_received'

        return super().create(vals)

    def offer_accepted(self):
        self.ensure_one()

        self.status = 'accepted'
        self.property_id.buyer_id = self.partner_id
        self.property_id.selling_price = self.price
        self.property_id.status = 'offer_accepted'

        existing_offers = self.property_id.offer_ids - self
        if existing_offers:
            existing_offers.status = 'refused'

    def offer_refused(self):
        self.ensure_one()
        self.status = 'refused'
