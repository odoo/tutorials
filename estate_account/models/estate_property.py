from odoo import Command, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_set_sold_state(self):

        self.env["account.move"].create(
            {
                "name": "INV/" + self.name,
                "partner_id": self.buyer_id,
                "move_type": "out_receipt",
                "journal_id": self.env["account.journal"]
                .search([("type", "=", "general")], limit=1)
                .id,  # Dynamic retrieval of journal account id
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Payment",
                            "quantity": 1,
                            "price_unit": self.selling_price * 0.6,
                        },
                    ),
                    Command.create(
                        {
                            "name": "Administrative Fees",
                            "quantity": 1,
                            "price_unit": 100.00,
                        },
                    ),
                ],
            },
        )

        return super().action_set_sold_state()
