from odoo import Command, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        res = super().action_sold()
        # Agents have no accounting rights: make sure they may sell these
        # properties, then create the invoices as superuser.
        self.check_access("write")
        journal = self.env["account.journal"].sudo().search([
            *self.env["account.journal"]._check_company_domain(self.env.company),
            ("type", "=", "sale"),
        ], limit=1)
        for record in self:
            self.env["account.move"].sudo().create(
                {
                    "partner_id": record.buyer_id.id,
                    "move_type": "out_invoice",
                    "journal_id": journal.id,
                    "invoice_line_ids": [
                        Command.create({
                            "name": f"{record.name} - 6% commission",
                            "quantity": 1,
                            "price_unit": record.selling_price * 0.06,
                        }),
                        Command.create({
                            "name": "Administrative fees",
                            "quantity": 1,
                            "price_unit": 100.00,
                        }),
                    ],
                }
            )
        return res
