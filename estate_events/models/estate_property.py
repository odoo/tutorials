from odoo import api, fields, models


class EstateProperty(models.Model):
    _description = "Real Estate Property"
    _inherit = 'estate.property'

    event_ids = fields.One2many('event.event', 'property_id')
    attendee_ids = fields.Many2many(
        'res.partner', compute="_compute_attendee_ids", store=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env['event.event'].create(
            [
                {
                    'name': f"Open House Event for {record.name}",
                    'property_id': record.id,
                }
                for record in records
            ]
        )
        return records

    @api.depends(
        'event_ids.registration_ids.partner_id', 'event_ids.registration_ids.state'
    )
    def _compute_attendee_ids(self):
        for record in self:
            done_registrations = record.event_ids.registration_ids.filtered(
                lambda r: r.state == 'done' and r.partner_id
            )
            record.attendee_ids = done_registrations.partner_id
