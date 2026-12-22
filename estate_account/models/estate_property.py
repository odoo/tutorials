from odoo import Command, models
from odoo.exceptions import UserError


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        res = super().action_sold()
        for record in self:
            if not record.buyer_id.id:
                raise UserError("You have to accept an offer from a buyer first !")
            self.env["account.move"].create(
                {
                    "partner_id": record.buyer_id.id,
                    "move_type": "out_invoice",
                    "invoice_line_ids": [
                        Command.create(
                            {
                                "name": "6% of selling price",
                                "quantity": 1,
                                "price_unit": record.selling_price * 0.06,
                            },
                        ),
                        Command.create(
                            {
                                "name": "Admin fees",
                                "quantity": 1,
                                "price_unit": 100.00,
                            },
                        ),
                    ],
                },
            )
        return res
