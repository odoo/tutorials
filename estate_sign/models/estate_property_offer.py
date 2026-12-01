from odoo import models


class EstatePropertyOffer(models.Model):
    _inherit = "estate.property.offer"

    def action_accept(self):
        super().action_accept()
        return self.after_offer_accept()

    def after_offer_accept(self):
        self.ensure_one()
        deal = self.env["estate.property.offer.deal"].search(
            [("offer_id", "=", self.id)], limit=1
        )
        if not deal:
            deal = self.env["estate.property.offer.deal"].create(
                {
                    "name": f"Deal - {self.property_id.name}",
                    "property_id": self.property_id.id,
                    "offer_id": self.id,
                }
            )
        return {
            "type": "ir.actions.act_window",
            "name": "Offer Deal",
            "res_model": "estate.property.offer.deal",
            "view_mode": "form",
            "res_id": deal.id,
            "target": "current",
        }
