# estate_sign/models/estate_property.py
from odoo import fields, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    signature_pending = fields.Boolean(compute="_compute_signature_pending")

    def _compute_signature_pending(self):
        self.ensure_one()
        self.signature_pending = bool(
            self.env["estate.offer.deal"].search_count(
                [
                    ("property_id", "in", self.id),
                    ("deal_stage", "=", "new"),
                    ("sign_request_id.state", "in", ["sent", "shared"]),
                ]
            )
        )
