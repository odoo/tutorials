from odoo import Command, models

COMMISSION_RATE = 0.06
ADMINISTRATIVE_FEE = 100.0


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        self.check_access('write')
        res = super().action_sold()
        for record in self:
            self.env["account.move"].sudo().create({
                "partner_id": record.buyer_id.id,
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    Command.create({
                        "name": "Property Sale Brokerage Fee",
                        "quantity": 1,
                        "price_unit": record.selling_price * COMMISSION_RATE
                    }),
                    Command.create({
                        "name": "Administration Fee",
                        "quantity": 1,
                        "price_unit": ADMINISTRATIVE_FEE
                    })
                ]
            })
        return res
