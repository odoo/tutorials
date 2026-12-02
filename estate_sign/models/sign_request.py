from odoo import models


class SignRequest(models.Model):
    _inherit = "sign.request"

    def _refuse(self, refuser, refusal_reason):

        return super(
            SignRequest, self.with_context(estate_refusal_reason=refusal_reason)
        )._refuse(refuser, refusal_reason)

    def write(self, vals):
        if "state" not in vals:
            return super().write(vals)

        old_states = {request.id: request.state for request in self}
        res = super().write(vals)

        changed = self.filtered(lambda r: old_states.get(r.id) != r.state)
        deals = self.env["estate.offer.deal"].search(
            [
                ("sign_request_id", "in", changed.ids),
                ("deal_stage", "=", "new"),
            ]
        )
        reason = self.env.context.get("estate_refusal_reason")
        for deal in deals:
            state = deal.sign_request_id.state
            if state == "signed":
                deal._mark_signed()
            elif state in ("refused", "canceled"):
                deal._mark_refused(reason)
        return res
