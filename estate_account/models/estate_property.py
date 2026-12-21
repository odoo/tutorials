import logging

from odoo import Command, models

_logger = logging.getLogger(__name__)


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        for prop in self:
            _logger.info(
                "estate_account: creating invoice for property %s (partner_id=%s)",
                prop.id,
                prop.partner_id.id,
            )
            self.env["account.move"].create({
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
        return super().action_sold()