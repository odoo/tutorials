from odoo import api, models


class EventRegistration(models.Model):
    _inherit = 'event.registration'

    def _ensure_registration_to_partner(self):
        for registration in self.filtered(
            lambda r: r.state == 'done' and not r.partner_id
        ):
            partner = False
            # don't create the partner if exist
            if registration.email:
                partner = self.env['res.partner'].search(
                    [('email', '=', registration.email)], limit=1
                )
            if not partner:
                partner = self.env['res.partner'].create(
                    {
                        'name': registration.name
                        or registration.email
                        or 'Event Attendee',
                        'email': registration.email,
                        'phone': registration.phone,
                    }
                )
            registration.partner_id = partner

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._ensure_registration_to_partner()
        return records

    def write(self, vals):
        res = super().write(vals)
        if vals.get('state') == 'done':
            self._ensure_registration_to_partner()
        return res
