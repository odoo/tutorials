from odoo import Command, models


class EstateProperty(models.Model):
    _inherit = 'estate.property'

    def action_set_sold(self):
        self.env['account.move'].create(
            {
                'name': f'Invoice {self.name}',
                'partner_id': self.buyer_id,
                'move_type': 'out_invoice',
                'journal_id': 1,
                'invoice_line_ids': [
                    Command.create({
                        'name': 'Administrative Fees',
                        'quantity': 1,
                        'price_unit': 100.00,
                    }),
                    Command.create({
                        'name': 'Property Cut',
                        'quantity': 1,
                        'price_unit': self.selling_price * 0.06,
                    }),
                ],
            },
        )

        return super().action_set_sold()
