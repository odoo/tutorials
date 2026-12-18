from odoo import api, fields, models


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for offer in self:
            reference_date = (
                fields.Date.to_date(offer.create_date) or fields.Date.today()
            )
            offer.date_deadline = fields.Date.add(
                reference_date, days=offer.validity
            )

    def _inverse_date_deadline(self):
        for offer in self:
            if offer.date_deadline:
                reference_date = (
                    fields.Date.to_date(offer.create_date) or fields.Date.today()
                )
                offer.validity = (offer.date_deadline - reference_date).days
