from odoo import fields, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        for record in self:
            journal = self.env['account.journal'].search([('name', '=', 'Sales')])
            self.env["account.move"].create(
                {
                    "partner_id": record.buyer_id,
                    "move_type": "out_invoice",
                    "journal_id": journal.id,
                    "invoice_line_ids": [
                        fields.Command.create({
                            "name": record.name,
                            "quantity": 1,
                            "price_unit": record.selling_price * 0.06,
                        }),
                        fields.Command.create({
                            "name": "administrative fees",
                            "quantity": 1,
                            "price_unit": 100.00,
                        }),
                    ],
                },
            )
        return super().action_sold()
