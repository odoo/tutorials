from odoo import fields, models


class EstatePropertyRefuseLowOffer(models.TransientModel):
    _name = "estate.property.refuse.low.offer"
    _description = "Real Estate Refuse Low Offers"
    _transient_max_hours = 0.0833  # 5 minutes

    property_id = fields.Many2one(
        comodel_name="estate.property",
        required=True,
        readonly=True
    )

    min_price = fields.Float(required=True)

    def action_refuse_low_offers(self):
        self.ensure_one()
        self.property_id.offer_ids.filtered(
            lambda offer: not offer.status and offer.price < self.min_price
        ).write({"status": "refused"})
