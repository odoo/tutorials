from odoo import models, fields, Command

class EstateProperty(models.Model):
    _inherit = ['estate.property']

    def action_set_sold_state(self):
        
        self.env['account.move'].create(
            {
                'name': 'INV ' + self.name,
                'partner_id': self.buyer_id, 
                'move_type': 'out_invoice', 
                'journal_id': 1,
                'line_ids': [
                    Command.create({
                        'name': 'Property',
                        'quantity': 1,
                        'price_unit': self.selling_price * 0.06,
                    }),
                    Command.create({
                        'name': 'Administrative fees',
                        'quantity': 1,
                        'price_unit': 100
                    })
                ]
            }
        )

        return super().action_set_sold_state()