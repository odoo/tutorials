from odoo import models, Command


class EstateProperty(models.Model):
    _inherit = 'estate.property'

    def action_sold_property(self):
        super().action_sold_property()

        for record in self:
            record.env['account.move'].create({
                'partner_id': record.buyer_id.id,
                'move_type': 'out_invoice',
                'invoice_line_ids': [
                    Command.create({
                        'name': f"6% of {record.name} Property selling price",
                        'price_unit': record.selling_price * 0.06,
                        'quantity': 1
                    }),
                    Command.create({
                        'name': "Administrative Fees",
                        'price_unit': 100,
                        'quantity': 1
                    })]
            })
