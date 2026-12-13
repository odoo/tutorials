from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePorpertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'), ('refused', 'Refused')
    ])
    validity = fields.Integer(default=7)

    # Compute Fields
    date_deadline = fields.Date(
        compute="_compute_date_deadline", inverse="_inverse_date_deadline")

    # Relational Fields
    partner_id = fields.Many2one("res.partner", "Partner", required=True)
    property_id = fields.Many2one(
        "estate.property", "Property", required=True, ondelete='cascade')
    property_type_id = fields.Many2one(
        related="property_id.property_type_id", string="Property Type", store=True)

    _check_offer_price = models.Constraint(
        'CHECK(price > 0)',
        'The offer price must be positive !'
    )

    # Compute Methods
    @api.depends("validity")
    def _compute_date_deadline(self):
        for record in self:
            create_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = fields.Date.add(
                create_date, days=record.validity)

    # Inverse Methods
    def _inverse_date_deadline(self):
        for record in self:
            record.validity = (record.date_deadline -
                               record.create_date.date()).days

    # Action Methods
    def action_set_offer_status_accept(self):
        self.ensure_one()
        self.status = 'accepted'
        self.property_id.buyer_id = self.partner_id
        self.property_id.selling_price = self.price
        self._make_excluded_offers_refused()
        return True

    def action_set_offer_status_refuse(self):
        self.ensure_one()
        self.status = 'refused'
        return True

    # Helper Method : Refuse all offers except the current one
    def _make_excluded_offers_refused(self):
        for offer in self.property_id.offer_ids.filtered(lambda o: o.id != self.id):
            offer.status = 'refused'

    # CRUD Methods
    @api.model_create_multi
    def create(self, val_list):
        for val in val_list:
            property_id = val.get('property_id')
            property = self.env['estate.property'].browse(property_id)
            existing_max_offer_price = max(
                property.offer_ids.mapped('price'), default=0.0)
            if val.get('price') < existing_max_offer_price:
                raise ValidationError(
                    f"offer price {val['price']} must be greate then existing offer price : {existing_max_offer_price}")
            if property.state == 'new':
                property.state = 'offer_received'
        return super().create(val_list)
