from odoo import models
from odoo.fields import Command


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold_status(self):
        result = super().action_sold_status()
        for SingleProperty in self:

            self.env["account.move"].create({
                "partner_id": SingleProperty.buyer_id.id,
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    Command.create({
                        "name": "Property sold",
                        "quantity": 1,
                        "price_unit": SingleProperty.selling_price * 0.06,
                    }),
                    Command.create({
                        "name": "Administrative fees",
                        "quantity": 1,
                        "price_unit": 100.0,
                    }),
                ],
            })

        return result
