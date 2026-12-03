from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _inherit = "estate.property.offer"

    partner_id = fields.Many2one(required=False)
    registration_id = fields.Many2one(
        "event.registration",
        string="Event Attendee",
        domain="[('event_id', '=', parent.event_id), ('state', '=', 'done')]",
    )

    @api.constrains("partner_id")
    def _check_partner_id(self):
        for offer in self:
            if not offer.partner_id:
                raise ValidationError(
                    self.env._("An offer must have a buyer/attendee.")
                )

    @api.onchange("registration_id")
    def _onchange_registration_id(self):
        if self.registration_id and self.registration_id.partner_id:
            self.partner_id = self.registration_id.partner_id

    @api.model_create_multi
    def create(self, vals_list):
        reg_ids = [
            vals["registration_id"] for vals in vals_list if vals.get("registration_id")
        ]
        registrations = {
            reg.id: reg for reg in self.env["event.registration"].browse(reg_ids)
        }
        for vals in vals_list:
            reg_id = vals.get("registration_id")
            if reg_id and reg_id in registrations:
                vals["partner_id"] = self._get_or_create_partner(
                    registrations[reg_id]
                ).id
        return super().create(vals_list)

    def write(self, vals):
        if vals.get("registration_id"):
            registration = self.env["event.registration"].browse(
                vals["registration_id"]
            )
            vals["partner_id"] = self._get_or_create_partner(registration).id
        return super().write(vals)

    @api.model
    def _get_or_create_partner(self, registration):
        if registration.partner_id:
            return registration.partner_id
        partner = False
        if registration.email:
            partner = self.env["res.partner"].search(
                [("email", "=", registration.email)], limit=1
            )
        if not partner:
            partner = self.env["res.partner"].create(
                {
                    "name": registration.name or self.env._("Event Attendee"),
                    "email": registration.email,
                    "phone": registration.phone,
                }
            )
        registration.partner_id = partner.id
        return partner
