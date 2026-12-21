import logging

from odoo import Command, models

_logger = logging.getLogger(__name__)


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        account_move_vals = []
        for prop in self:
            _logger.info(
                "estate_account: preparing invoice for property %s (partner_id=%s)",
                prop.id,
                prop.partner_id.id,
            )
            account_move_vals.append({
                "partner_id": prop.partner_id.id,
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    Command.create({
                        "name": prop.name,
                        "quantity": 1.0,
                        "price_unit": prop.selling_price * 0.06,
                    }),
                    Command.create({
                        "name": "Administrative fees",
                        "quantity": 1.0,
                        "price_unit": 100.0,
                    }),
                ],
            })
        self.env["account.move"].create(account_move_vals)
        return super().action_sold()
