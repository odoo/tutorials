from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class EstatePropertyOffers(models.Model):
    _name = "estate.property.offer"
    _description = "Property offers"

    price = fields.Float("Price", required=True)
    status = fields.Selection(
        string="Offer status",
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one(
        string="Partner",
        comodel_name="res.partner",
        required=True,
    )

    property_id = fields.Many2one(
        string="Property",
        comodel_name="estate.property",
    )

    validity = fields.Integer(
        string="Validity",
        inverse="_inverse_validity",
        compute="_compute_validity",
    )

    date_deadline = fields.Date(
        string="Deadline",
    )

    created_date = fields.Date(
        string="Created date",
        readonly=True,
        default=fields.Date.today(),
    )

    @api.depends("created_date", "date_deadline")
    def _compute_validity(self):
        for record in self:
            if record.date_deadline:
                diff = record.date_deadline - (
                    record.created_date or fields.Date.today()
                )
                record.validity = int(diff.days)
            else:
                record.validity = 0

    def _inverse_validity(self):
        for record in self:
            if record.created_date:
                record.date_deadline = record.created_date + relativedelta(
                    days=+record.validity,
                )
            else:
                record.date_deadline = fields.Date.today() + relativedelta(
                    days=+record.validity,
                )

    def action_accept(self):
        for record in self:
            l = 1
        # if "accepted" in record.property_id.offer_ids
        return True
