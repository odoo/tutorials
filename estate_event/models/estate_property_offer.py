from odoo import fields, models


class EstatePropertyOffer(models.Model):
    _inherit = "estate.property.offer"

    event_id = fields.Integer(related="property_id.event_id")
    partner_id = fields.Many2one(
        "event.registration",
        domain="[('event_id', '=',event_id),('state','=','done')]",
        required=True,
    )

    def action_offer_accept(self):
        self.status = "accepted"
        records = self.property_id.offer_ids
        self.property_id.selling_price = self.price
        self.property_id.buyer_id = self.partner_id
        self.property_id.state = "offer_accepted"

        for record in records:
            if self.id != record.id:
                record.status = "refuse"
