from odoo import Command, fields, models


class EstatePropertyOfferDeal(models.Model):
    _name = "estate.property.offer.deal"
    _description = "Offer Deal for Estate Property"

    name = fields.Char(required=True, default="New Deal", readonly=True)
    property_id = fields.Many2one(
        "estate.property",
        string="Property",
        required=True,
        readonly=True,
    )
    offer_id = fields.Many2one(
        "estate.property.offer",
        string="Offer",
        required=True,
        readonly=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Buyer",
        related="offer_id.partner_id",
    )
    price = fields.Float(
        string="Deal Price",
        related="offer_id.price",
    )

    status = fields.Selection(
        selection=[
            ("new", "New"),
            ("sent", "Sent for Signature"),
            ("signed", "Signed"),
            ("cancel", "Cancelled"),
        ],
        default="new",
    )
    cancel_reason = fields.Text(string="Buyer Cancel Reason", readonly=True)

    sign_template_id = fields.Many2one(
        "sign.template", string="Signature Template", default=2
    )
    sign_request_id = fields.Many2one(
        "sign.request", string="Signature Request", readonly=True, copy=False
    )
    sign_state = fields.Selection(related="sign_request_id.state", string="Sign Status")

    def action_send_sign(self):
        for record in self:
            roles = record.sign_template_id.sign_item_ids.responsible_id
            role = roles[:1] or self.env["sign.item.role"].search([], limit=1)
            sign_request = self.env["sign.request"].create(
                {
                    "template_id": record.sign_template_id.id,
                    "reference": f"Deal - {record.property_id.name}",
                    "request_item_ids": [
                        Command.create(
                            {
                                "partner_id": record.partner_id.id,
                                "role_id": role.id,
                            }
                        )
                    ],
                }
            )
            record.write(
                {
                    "sign_request_id": sign_request.id,
                    "status": "sent",
                }
            )
        return True
