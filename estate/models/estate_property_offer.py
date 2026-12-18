from odoo import api, fields, models, _
from odoo.exceptions import UserError
from datetime import timedelta


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"

    price = fields.Float()
    status = fields.Selection(
        string="Status",
        selection=[("accepted", "Accepted"), ("refused", "Refused")],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(compute="_compute_date_deadline", inverse="_inverse_date_deadline")

    _check_price = models.Constraint("CHECK (price > 0)", "An offer price must be strictly positive.")

    @api.depends("validity")
    def _compute_date_deadline(self):
        for record in self:
            record.date_deadline = timedelta(days=record.validity) + (record.create_date if record.create_date else fields.Date.today())

    def _inverse_date_deadline(self):
        for record in self:
            record.validity = (record.date_deadline - record.create_date.date()).days

    def action_accept(self):
        for record in self:
            for offer in record.property_id.offer_ids:
                if offer.status == "accepted" and offer != record:
                    raise UserError(_("There is already an accepted offer for this property."))
            record.status = "accepted"
        return True

    def action_refuse(self):
        for record in self:
            record.status = "refused"
        return True
