from odoo import Command, _, models
from odoo.exceptions import UserError


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        properties_to_invoice = self.filtered(
            lambda property_record: property_record.state != "sold"
        )
        if any(
            property_record.state != "cancelled" and not property_record.buyer_id
            for property_record in properties_to_invoice
        ):
            raise UserError(_("Accept an offer before selling a property."))

        result = super().action_sold()
        for property_record in properties_to_invoice:
            self.env["account.move"].create(
                {
                    "partner_id": property_record.buyer_id.id,
                    "move_type": "out_invoice",
                    "invoice_line_ids": [
                        Command.create(
                            {
                                "name": _("6% of selling price"),
                                "quantity": 1,
                                "price_unit": property_record.selling_price * 0.06,
                            }
                        ),
                        Command.create(
                            {
                                "name": _("Administrative fees"),
                                "quantity": 1,
                                "price_unit": 100.0,
                            }
                        ),
                    ],
                }
            )
        return result
