from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare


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
            offer.date_deadline = fields.Date.add(reference_date, days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self:
            if offer.date_deadline:
                reference_date = (
                    fields.Date.to_date(offer.create_date) or fields.Date.today()
                )
                offer.validity = (offer.date_deadline - reference_date).days

    @api.model_create_multi
    def create(self, vals_list):
        default_property_id = self.default_get(["property_id"]).get("property_id")
        prices_by_property = {}
        for vals in vals_list:
            property_id = vals.get("property_id") or default_property_id
            if property_id:
                prices_by_property.setdefault(property_id, []).append(
                    vals.get("price", 0.0),
                )

        property_model = self.env["estate.property"]
        for property_id, new_prices in prices_by_property.items():
            property_record = property_model.browse(property_id)
            prices = property_record.offer_ids.mapped("price") + new_prices
            highest_price = max(prices, default=0.0)
            if any(
                float_compare(price, highest_price, precision_digits=2) < 0
                for price in new_prices
            ):
                raise ValidationError(
                    _("An offer cannot be lower than an existing offer.")
                )

        offers = super().create(vals_list)
        properties = offers.mapped("property_id").filtered(
            lambda property_record: property_record.state == "new"
        )
        properties.write({"state": "offer_received"})
        return offers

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
                raise UserError(_("Only one offer can be accepted for a property."))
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
