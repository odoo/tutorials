from odoo import Command, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_to_sold(self):
        self.check_access("write")
        result = super().action_to_sold()
        for record in self:
            self.env["account.move"].sudo().create({
                'move_type': 'out_invoice',
                'partner_id': record.buyer_id.id,
                "invoice_line_ids": [
                    Command.create({
                        "name": "Property Price",
                        "quantity": 1,
                        "price_unit": record.selling_price
                    }),
                    Command.create({
                        "name": "Salesperson Commission",
                        "quantity": 1,
                        "price_unit": record.selling_price * 0.06
                    }),
                    Command.create({
                        "name": "Administrative Fees",
                        "quantity": 1,
                        "price_unit": 100
                    }),
                ]
            })

        return result
