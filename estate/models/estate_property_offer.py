from odoo import api, models, fields
from odoo.exceptions import UserError
from odoo.tools import float_compare


class EstatePropertyOffer(models.Model):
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
                                inverse="_inverse_date_deadline")
    partner_id = fields.Many2one(comodel_name='res.partner', required=True)
    property_id = fields.Many2one(
        comodel_name='estate.property', required=True)
    property_type_id = fields.Many2one(related="property_id.property_type_id",
                                       store=True)

    _check_price = models.Constraint(
        'CHECK(price > 0)',
        'The Price must be strictly positive!'
    )

    @api.depends('create_date', 'validity')
    def _compute_deadline(self):
        for record in self:
            create_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = fields.Date.add(
                create_date, days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            create_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.validity = (record.date_deadline - create_date).days

    @api.model_create_multi
    def create(self, vals_list):
        property_ids = [vals.get('property_id') for vals in vals_list]
        properties = self.env['estate.property'].browse(property_ids)
        property_id_to_property = dict(zip(property_ids, properties))

        for vals in vals_list:
            offer_property = property_id_to_property.get(
                vals.get('property_id'))
            if offer_property and \
                    float_compare(offer_property.best_price, vals.get('price'), precision_digits=2) >= 0:
                raise UserError(self.env._("The price must be greater than %s!" %
                                offer_property.best_price))

        created_offers = super().create(vals_list)

        created_offers_properties = created_offers.property_id.filtered(
            lambda property: property.status == 'new')
        created_offers_properties.write({'status': 'offer_received'})

        return created_offers

    def action_offer_accepted(self):
        self.ensure_one()

        self.status = 'accepted'
        self.property_id.buyer_id = self.partner_id
        self.property_id.selling_price = self.price
        self.property_id.status = 'offer_accepted'

        existing_offers = self.property_id.offer_ids - self
        if existing_offers:
            existing_offers.status = 'refused'

    def action_offer_refused(self):
        self.ensure_one()
        self.status = 'refused'
