from datetime import date, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare
from odoo.tools.translate import _


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"

    # Fields
    name = fields.Char(string="Title", required=True)
    description = fields.Text(string="Description")
    postcode = fields.Char(string="Postal Code")
    available_from = fields.Date(
        string="Available From",
        copy=False,
        default=date.today() + timedelta(30 * 3),
    )
    expected_price = fields.Float(string="Expected Price", required=True)
    selling_price = fields.Float(string="Selling Price", readonly=True, copy=False)
    bedrooms = fields.Integer(string="Bedrooms")
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer(string="Facades")
    garage = fields.Boolean(string="Garage")
    garden = fields.Boolean(string="Garden")
    garden_area = fields.Integer(string="Garden Area (sqm)", invisible="garden")
    garden_orientation = fields.Selection(
        string="Orientation",
        selection=[
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ],
        help="Select the orientation of the garden",
        invisible="garden",
    )
    active = (fields.Boolean(default=True),)
    state = fields.Selection(
        string="Status",
        selection=[
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        copy=False,
        default="new",
    )
    total_area = fields.Integer(compute="_compute_total_area")
    best_offer = fields.Float(compute="_compute_best_offer")

    salesman_id = fields.Many2one(
        "res.users",
        default=lambda self: self.env.uid,
        string="Salesperson",
    )
    buyer_id = fields.Many2one(
        "res.partner",
        string="Buyer",
        copy=False,
    )
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")

    tag_ids = fields.Many2many("estate.property.tag", string="Estate Tags")
    offer_ids = fields.One2many(
        "estate.property.offer",
        "property_id",
        string="Offers",
    )

    @api.ondelete(at_uninstall=False)
    def ondelete(self):
        for record in self:
            if record.state != "new" and record.state != "cancelled":
                raise UserError(
                    _("Cannot delete property unless property is cancelled first"),
                )

    # Constraints
    _expected_price_strict_pos = models.Constraint(
        "CHECK(expected_price > 0)",
        "A property expected price must be strictly positive",
    )
    _sell_price_pos = models.Constraint(
        "CHECK(selling_price >= 0)",
        "A property selling price must be positive",
    )

    @api.constrains("selling_price", "expected_price")
    def _selling_price_above_90_per_expected(self):
        threshold = self.expected_price * 0.9
        if (
            float_compare(self.selling_price, threshold, precision_digits=2) == -1
            and self.selling_price
        ):
            raise ValidationError(
                _(
                    "The selling price cannot be lower than 90% of the expected price",
                ),
            )

    # Computed Fields
    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        self.total_area = self.living_area + self.garden_area

    @api.depends("offer_ids")
    def _compute_state(self):
        self.ensure_one()
        if self.state == "new":
            self.state = "offer_received"

    @api.depends("offer_ids.price")
    def _compute_best_offer(self):
        if self.offer_ids:
            self.best_offer = max(self.offer_ids.mapped("price"))
        else:
            self.best_offer = None

    # On Change
    @api.onchange("garden")
    def _onchange_garden(self):
        self.ensure_one()
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = None
            self.garden_orientation = None

    # Public Functions
    def cancel_property_action(self):
        self.ensure_one()
        if self.state == "sold":
            raise UserError(_("Sold property cannot be cancelled"))
        self.state = "cancelled"

    def sold_property_action(self):
        self.ensure_one()
        if self.state != "offer_accepted":
            raise UserError(
                _(
                    "Property cannot be sold. An offer must be accepted and it cannot be cancelled",
                ),
            )
        self.state = "sold"
