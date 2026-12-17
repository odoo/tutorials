from datetime import date, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.translate import _


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"

    name = fields.Char(string="Title", required=True)
    description = fields.Text(string="Description")
    postcode = fields.Char(string="Postal Code")
    available_from = fields.Date(
        string="Available From",
        copy=False,
        default=date.today() + timedelta(30 * 3),
    )
    expected_price = fields.Float(string="Expected Price", required=True)
    selling_price = fields.Float(string="Selling Price", readonly=False, copy=False)
    bedrooms = fields.Integer(string="Bedrooms")
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer(string="Facades")
    garage = fields.Boolean(string="Garage")
    garden = fields.Boolean(string="Garden")
    garden_area = fields.Integer(string="Garden Area (sqm)")
    garden_orientation = fields.Selection(
        string="Orientation",
        selection=[
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ],
        help="Select the orientation of the garden",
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

    salesman_id = fields.Many2one("res.partner", string="Salesman")
    buyer_id = fields.Many2one("res.partner", string="Buyer")

    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    tag_ids = fields.Many2many("estate.property.tag", string="Estate Tags")
    offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")

    total_area = fields.Integer(compute="_compute_total_area")
    best_offer = fields.Float(compute="_compute_best_offer")

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        self.ensure_one()
        self.total_area = self.living_area + self.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_offer(self):
        self.ensure_one()
        if self.offer_ids:
            self.best_offer = max(self.offer_ids.mapped("price"))
        else:
            self.best_offer = None

    @api.onchange("garden")
    def _onchange_garden(self):
        self.ensure_one()
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = None
            self.garden_orientation = None

    def cancel_property_action(self):
        self.ensure_one()
        if self.state == "sold":
            raise UserError(_("Sold property cannot be cancelled"))

        self.state = "cancelled"

    def sold_property_action(self):
        self.ensure_one()
        if self.state == "cancelled":
            raise UserError(_("Cancelled property cannot be sold"))
        self.state = "sold"
