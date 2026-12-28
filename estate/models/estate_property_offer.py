from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.float_utils import float_compare


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"

    price = fields.Float(required=True)

    status = fields.Selection(
        [
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )

    deadline = fields.Date(string="Deadline")

    partner_id = fields.Many2one(
        "res.partner",
        required=True,
    )

    property_id = fields.Many2one(
        "estate.property",
        required=True,
    )

    _check_price = models.Constraint("CHECK(price > 0)", "The offer price must be strictly positive.")

    def action_accept(self):
        for offer in self:
            offer.status = "accepted"
            offer.property_id.state = "offer_accepted"
            offer.property_id.selling_price = offer.price
            offer.property_id.buyer_id = offer.partner_id
            other_offers = offer.property_id.offer_ids - offer
            other_offers.write({"status": "refused"})
        return True

    def action_refuse(self):
        for offer in self:
            offer.status = "refused"
        return True

    @api.model_create_multi
    def create(self, vals_list):
        property_ids = [vals.get("property_id") for vals in vals_list if vals.get("property_id")]
        estate_properties = self.env["estate.property"].browse(property_ids)

        for estate_property in estate_properties:
            if estate_property.state in ["offer_accepted", "sold", "cancelled"]:
                raise UserError(self.env._(
                    "You cannot create an offer for a property that is already accepted, sold or cancelled.",
                ))

        best_prices = {prop.id: prop.best_price for prop in estate_properties}
        for vals in vals_list:
            best_price = best_prices.get(vals.get("property_id"), 0.0)
            if float_compare(vals.get("price", 0.0), best_price, precision_digits=2) < 0:
                raise UserError(self.env._(
                    "The offer must be higher than the best existing offer (%(best_price)s).",
                    best_price=best_price,
                ))

        offers = super().create(vals_list)

        for offer in offers:
            if offer.property_id.state == "new":
                offer.property_id.state = "offer_received"

        return offers
