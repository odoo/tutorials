from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero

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


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "An estate property"
    _order = "id desc"

    name = fields.Char("Estate Name", required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        "Available From",
        copy=False,
        default=lambda self: fields.Date.today() + relativedelta(months=3),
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
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    salesperson_id = fields.Many2one("res.users", default=lambda self: self.env.uid)
    buyer_id = fields.Many2one("res.partner", copy=False)
    tag_ids = fields.Many2many("estate.property.tag", string="Tags")
    offer_ids = fields.One2many("estate.property.offer", "property_id")
    active = fields.Boolean("Active", default=True)
    state = fields.Selection(STATE, required=True, copy=False, default="new")

    _check_expected_price = models.Constraint(
        "CHECK(expected_price >=0)",
        "The price cannot be below 0 !",
    )
    _check_selling_price = models.Constraint(
        "CHECK(selling_price >=0)",
        "The price cannot be below 0 !",
    )

    @api.depends("living_area", "garden", "garden_area")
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

    @api.constrains("selling_price", "expected_price")
    def _check_selling_price_above_90(self):
        for record in self:
            offer = record.get_accepted_offer()
            if offer and record.state == "sold":
                if not float_is_zero(record.selling_price, precision_digits=2):
                    if (
                        float_compare(
                            record.selling_price,
                            record.expected_price * 0.9,
                            precision_digits=2,
                        )
                        < 0
                    ):
                        raise ValidationError(
                            record.env._(
                                "The selling price cannot be under 90 percent of the expected price.",
                            ),
                        )

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = False

    @api.ondelete(at_uninstall=False)
    def _unlink_if_state_new_or_cancelled(self):
        for record in self:
            if not record.state in ("new", "cancelled"):
                raise UserError(
                    record.env._("Can't delete a property that isn't New or Cancelled"),
                )

    def cancel_sale(self):
        for record in self:
            if record.state == "sold":
                raise UserError(record.env._("A sold property cannot be cancelled !"))
            record.state = "cancelled"

    def sell_property(self):
        for record in self:
            if record.state == "cancelled":
                raise UserError(record.env._("A cancelled property cannot be sold !"))
            offer = record.get_accepted_offer()
            if offer:
                record.state = "sold"
                record.selling_price = offer.price
                record.buyer_id = offer.partner_id
            else:
                raise UserError(record.env._("This property has no accepted offer !"))

    def get_accepted_offer(self):
        self.ensure_one()
        if self.offer_ids:
            offers = self.offer_ids
            for offer in offers:
                if offer.status == "accepted":
                    return offer
        return None
