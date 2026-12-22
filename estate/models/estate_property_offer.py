from odoo import _, api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"

    _price_positive = models.Constraint(
        "CHECK(price > 0)",
        "The offer price must be strictly positive.",
    )

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
        readonly=True,
    )
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True,
    )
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

    def action_accept(self):
        for offer in self:
            if offer.status == "refused":
                raise UserError(_("A refused offer cannot be accepted."))
            accepted_offers = offer.property_id.offer_ids.filtered(
                lambda other_offer: (
                    other_offer != offer and other_offer.status == "accepted"
                )
            )
            if accepted_offers:
                raise UserError(
                    _("Only one offer can be accepted for a property.")
                )
            offer.status = "accepted"
            offer.property_id.selling_price = offer.price
            offer.property_id.buyer_id = offer.partner_id
        return True

    def action_refuse(self):
        for offer in self:
            if offer.status == "accepted":
                raise UserError(_("An accepted offer cannot be refused."))
            offer.status = "refused"
        return True
