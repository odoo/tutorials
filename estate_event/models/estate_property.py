from odoo import api, fields, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    event_id = fields.Integer()
    buyer_id = fields.Many2one("event.registration")

    @api.model_create_multi
    def create(self, vals_list):
        record = super().create(vals_list)
        if vals_list:
            data = self.env["event.event"].create(
                {"name": "open house " + vals_list[0].get("name")}
            )
            record.event_id = data.id

        return record

    def action_open_event(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Open House Event",
            "res_model": "event.event",
            "view_mode": "form",
            "res_id": self.event_id,
            "target": "current",
        }
