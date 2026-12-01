from odoo import models


class SignRequest(models.Model):
    _inherit = "sign.request"

    def _sign(self):
        res = super()._sign()
        deals = self.env["estate.property.offer.deal"].search(
            [("sign_request_id", "in", self.ids)]
        )
        for deal in deals:
            deal.status = "signed"
            if deal.property_id.state == "offer_accepted":
                deal.property_id.action_sold()
        return res

    def cancel(self):
        res = super().cancel()
        deals = self.env["estate.property.offer.deal"].search(
            [
                ("sign_request_id", "in", self.ids),
                ("status", "!=", "signed"),
            ]
        )
        for deal in deals:
            deal.status = "cancel"
            if not deal.cancel_reason:
                deal.cancel_reason = "Signature request was cancelled."
            deal.offer_id.status = "refused"
            if deal.property_id.state == "offer_accepted":
                deal.property_id.write(
                    {
                        "state": "offer_received",
                    }
                )
        return res

    def _refuse(self, refuser, refusal_reason):
        res = super()._refuse(refuser, refusal_reason)
        if refusal_reason:
            deals = self.env["estate.property.offer.deal"].search(
                [("sign_request_id", "in", self.ids)]
            )
            deals.write({"cancel_reason": refusal_reason})
        return res
