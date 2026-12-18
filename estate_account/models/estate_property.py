from odoo import Command, models


class EstatePropertyInherited(models.Model):
    _inherit = "estate.property"

    def action_estate_property_accept(self):
        res = super(EstatePropertyInherited, self).action_estate_property_accept()

        for rec in self:
            self.env["account.move"].create(
                {
                    "partner_id": rec.buyer_id.id,
                    "move_type": "out_invoice",
                    "line_ids": [
                        Command.create(
                            {
                                "name": "6% of the selling price",
                                "quantity": 1.0,
                                "price_unit": 0.06 * rec.selling_price,
                            }
                        ),
                        Command.create(
                            {
                                "name": "Additional 100.0 for administrative fee",
                                "quantity": 1.0,
                                "price_unit": 100.0,
                            }
                        ),
                    ],
                }
            )
