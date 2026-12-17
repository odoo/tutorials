from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

# Selection lists

ORIENTATION = [
    ("north", "North"),
    ("south", "South"),
    ("east", "East"),
    ("west", "West"),
]

STATE = [
    ("new", "New"),
    ("received", "Offer Received"),
    ("accepted", "Offer Accepted"),
    ("sold", "Sold"),
    ("cancelled", "Cancelled"),
]

# Error messages

CANCELLING_ERROR_MSG = "A sold property cannot be cancelled !"
SELLING_STATE_ERROR_MSG = "A cancelled property cannot be sold !"
SELLING_OFFER_ERROR_MSG = "This property has no accepted offer !"
SELLING_PRICE_ERROR_MSG = (
    r"The selling price cannot be under 90% of the expected price."
)


class EstateProperty(models.Model):
    _name = "estate_property"
    _description = "An estate property"
    _check_expected_price = models.Constraint(
        "CHECK(expected_price >=0)",
        "The price cannot be below 0 !",
    )
    _check_selling_price = models.Constraint(
        "CHECK(selling_price >=0)",
        "The price cannot be below 0 !",
    )

    name = fields.Char("Estate Name", required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        "Available From",
        copy=False,
        default=fields.Date.today() + relativedelta(months=3),
    )
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer("Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(ORIENTATION)

    total_area = fields.Integer(compute="_compute_total_area")
    best_offer = fields.Float(compute="_compute_best_offer")

    property_type_id = fields.Many2one("estate_property_type", string="Property Type")
    salesperson_id = fields.Many2one("res.users", default=lambda self: self.env.uid)
    buyer_id = fields.Many2one("res.partner", copy=False)

    tag_ids = fields.Many2many("estate_property_tag", string="Tags")
    offer_ids = fields.One2many("estate_property_offer", "property_id")

    active = fields.Boolean("Active", default=True)
    state = fields.Selection(STATE, required=True, copy=False, default=STATE[0][0])

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            if record.garden:
                record.total_area = record.living_area + record.garden_area
            else:
                record.total_area = record.living_area

    @api.depends("offer_ids.price")
    def _compute_best_offer(self):
        for record in self:
            if record.offer_ids:
                prices = record.offer_ids.mapped("price")
                record.best_offer = max(prices)
            else:
                record.best_offer = 0.0

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = False

    def cancel_sale(self):
        for record in self:
            if record.state == "sold":
                raise UserError(CANCELLING_ERROR_MSG)
            record.state = "cancelled"

    def sell_property(self):
        for record in self:
            if record.state == "cancelled":
                raise UserError(SELLING_STATE_ERROR_MSG)
            offer = self.get_accepted_offer(record)
            if offer:
                record.state = "sold"
                record.selling_price = offer.price
                record.buyer_id = offer.partner_id
            else:
                raise UserError(SELLING_OFFER_ERROR_MSG)

    @api.constrains("selling_price")
    @api.onchange("selling_price", "expected_price")
    def _check_selling_price_above_90(self):
        for record in self:
            offer = self.get_accepted_offer(record)
            if offer and record.state == "sold":
                price_treshold = record.expected_price * 0.9
                if record.selling_price < price_treshold:
                    raise ValidationError(
                        SELLING_PRICE_ERROR_MSG,
                    )

    def get_accepted_offer(self, record):
        if record.offer_ids:
            offers = record.offer_ids
            for offer in offers:
                if offer.status == "accepted":
                    return offer
        return None
