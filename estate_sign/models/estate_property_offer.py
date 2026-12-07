from odoo import fields, models


class EstatePropertyOffer(models.Model):
    _inherit = "estate.property.offer"

    deal_ids = fields.One2many("estate.offer.deal", "offer_id")

    def action_accept(self):
        self.ensure_one()
        template_id = self.env["sign.template"].search([], limit=1)
        deal = self.deal_ids or self.env["estate.offer.deal"].create(
            {
                "offer_id": self.id,
                "template_id": template_id.id,
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Sign to accept offer"),
            "res_model": "estate.offer.deal",
            "res_id": deal.id,
            "view_mode": "form",
            "target": "new",
        }

    def _accept_offer(self):
        """Called only after signing: runs the base acceptance logic."""
        for offer in self:
            if offer.status == "accepted":
                continue
            super(EstatePropertyOffer, offer).action_accept()
        return True
