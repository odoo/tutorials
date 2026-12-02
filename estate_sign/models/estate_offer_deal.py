from odoo import Command, fields, models
from odoo.exceptions import UserError


class EstateOfferDeal(models.Model):
    _name = "estate.offer.deal"
    _description = "Estate Property Deal"

    offer_id = fields.Many2one("estate.property.offer", required=True)
    property_id = fields.Many2one(related="offer_id.property_id", store=True)
    salesperson_id = fields.Many2one("res.users", related="property_id.salesman_id")
    buyer_id = fields.Many2one("res.partner", related="offer_id.partner_id")
    price = fields.Float(related="offer_id.price")

    template_id = fields.Many2one(
        "sign.template", string="Sign Template", required=True
    )
    sign_request_id = fields.Many2one("sign.request", readonly=True, copy=False)
    deal_stage = fields.Selection(
        [("new", "New"), ("signed", "Signed"), ("cancel", "Cancel")],
        default="new",
        required=True,
    )
    cancel_reason = fields.Text()

    def action_send_for_signature(self):
        self.ensure_one()

        roles = self.template_id.sign_item_ids.responsible_id

        if not roles:
            raise UserError(
                self.env._(
                    "The template '%s' has no signature field with a role. "
                    "Open it in Sign and place a Signature field first.",
                    self.template_id.name,
                )
            )
        signer = self.buyer_id
        if not signer.email:
            raise UserError(
                self.env._("The buyer '%s' has no email address.", signer.name)
            )

        self.sign_request_id = self.env["sign.request"].create(
            {
                "template_id": self.template_id.id,
                "reference": f"Offer - {self.property_id.name} - {signer.name}",
                "request_item_ids": [
                    Command.create(
                        {
                            "partner_id": signer.id,
                            "role_id": roles[:1].id,
                        }
                    )
                ],
            }
        )
        self.property_id.message_post(
            body=self.env._(
                "Signature requested from %(buyer)s for the offer of %(price)s.",
                buyer=signer.name,
                price=self.price,
            ),
        )
        return {"type": "ir.actions.act_window_close"}

    def _mark_signed(self):
        for deal in self:
            deal.deal_stage = "signed"
            deal.property_id.message_post(
                body=self.env._(
                    "%(buyer)s signed the document. Offer of %(price)s accepted.",
                    buyer=deal.buyer_id.name,
                    price=deal.price,
                )
            )
        self.offer_id._accept_offer()
        self.property_id.state = "sold"

    def _mark_refused(self, reason=False):
        for deal in self:
            reason_text = reason or self.env._("No reason given")
            deal.write({"deal_stage": "cancel", "cancel_reason": reason_text})
            deal.offer_id.action_refuse()
            deal.property_id.message_post(
                body=self.env._(
                    "%(buyer)s refused to sign the offer of %(price)s. Reason: %(reason)s",
                    buyer=deal.buyer_id.name,
                    price=deal.price,
                    reason=reason_text,
                ),
            )
