from dateutil.relativedelta import relativedelta

from odoo import api, fields, models

STATUSES = [
    ("accepted", "Accepted"),
    ("refused", "Refused"),
]


class EstatePropertyOffer(models.Model):
    _name = "estate_property_offer"
    _description = "An offer made on a property"

    price = fields.Float()
    status = fields.Selection(STATUSES, copy=False)

    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_deadline",
        inverse="_inverse_deadline",
    )

    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate_property", required=True)

    @api.depends("validity", "create_date")
    def _compute_deadline(self):
        for record in self:
            if record.date_deadline:
                record.date_deadline = record.created_date.date() + relativedelta(
                    days=record.validity,
                )
            else:
                record.date_deadline = fields.Date.today() + relativedelta(
                    days=record.validity,
                )

    def _inverse_deadline(self):
        for record in self:
            if record.date_deadline:
                delta = record.date_deadline - fields.Date.today()
                record.validity = max(delta.days, 0)
            else:
                record.validity = 0
