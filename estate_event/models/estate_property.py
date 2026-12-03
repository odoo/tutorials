from odoo import api, fields, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    event_id = fields.Many2one(
        "event.event",
        string="Open House Event",
        readonly=True,
        copy=False,
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if records:
            events = self.env["event.event"].create(
                [
                    {"name": self.env._("Open House: %s", record.name)}
                    for record in records
                ]
            )
            for record, event in zip(records, events):
                record.event_id = event.id
        return records

    def action_open_event(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Open House Event"),
            "res_model": "event.event",
            "view_mode": "form",
            "res_id": self.event_id.id,
            "target": "current",
        }
