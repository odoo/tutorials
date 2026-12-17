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
        default=7,
    )

    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_validity",
    )

    created_date = fields.Date(
        string="Created date",
        readonly=True,
        default=fields.Date.today(),
    )

    @api.depends("created_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            record.date_deadline = record.created_date + relativedelta(
                days=+record.validity,
            )

    def _inverse_validity(self):
        for record in self:
            record.validity = record.date_deadline - record.created_date
