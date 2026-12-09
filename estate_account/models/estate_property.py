from odoo import models, Command


class EstatePropertyModel(models.Model):
    _inherit = 'estate.property'

    def sold_property(self):
        super().sold_property()

        self.env['account.move'].create({
            'partner_id': self.buyer_id.id,
            'move_type': 'out_invoice',
            'invoice_line_ids': [
                Command.create({
                    'name': f"6% of {self.name} Property selling price",
                    'price_unit': self.offer_ids.filtered(lambda offer: offer.status == 'accepted').price * 0.06,
                    'quantity': 1
                }),
                Command.create({
                    'name': "Administrative Fees",
                    'price_unit': 100,
                    'quantity': 1
                })]
        })
