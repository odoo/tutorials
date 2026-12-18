from odoo import Command, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def sold_property_action(self):

        journal_id = self.env["account.journal"].search([("name", "=", "Sales")])
        self.env["account.move"].create(
            {
                "partner_id": self.buyer_id,
                "move_type": "out_invoice",
                "journal_id": journal_id,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "6% sellers fee",
                            "quantity": 1,
                            "price_unit": self.selling_price * 0.06,
                        },
                    ),
                    Command.create(
                        {
                            "name": "$100 administrative fees",
                            "quantity": 1,
                            "price_unit": 100,
                        },
                    ),
                ],
            },
        )
        return super().sold_property_action()
