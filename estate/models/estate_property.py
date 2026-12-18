from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"

    name = fields.Char("Name", required=True)
    description = fields.Text("Description")
    postcode = fields.Char("Postcode")
    full_address = fields.Char("Address")
    date_availability = fields.Date(
        "Available from",
        copy=False,
        default=(fields.Date.today() + relativedelta(months=+3)),
    )
    expected_price = fields.Float("Expected price", required=True)
    selling_price = fields.Float("Selling price", readonly=True, copy=False)
    bedrooms = fields.Integer("# Bedrooms", required=True, default=2)
    living_area_sqm = fields.Integer("Living Area (sqm)", required=True)
    facades = fields.Integer("Facades", required=True)
    garage = fields.Boolean("Has garage", help="fill in if it has garage")
    garden = fields.Boolean("Has garden", help="fill in if it has garden")
    garden_area = fields.Integer("Garden area")
    garden_orientation = fields.Selection(
        string="Garden orientation",
        selection=[
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ],
    )
    active = fields.Boolean("Is active", default=True)
    status = fields.Selection(
        string="Status",
        selection=[
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        # readonly=True,
        required=True,
        copy=False,
        default="new",
    )

    property_type = fields.Many2one(
        string="Property type",
        comodel_name="estate.property_type",
    )

    salesperson = fields.Many2one(
        string="Sales person",
        comodel_name="res.users",
        default=lambda self: self.env.user,
    )

    buyer = fields.Many2one(
        string="Buyer",
        comodel_name="res.partner",
    )

    tags = fields.Many2many(
        string="Tags",
        comodel_name="estate.property_tags",
    )

    offers_ids = fields.One2many(
        string="Offers",
        comodel_name="estate.property.offer",
        inverse_name="property_id",
    )

    total_area = fields.Float(compute="_compute_total_area")

    best_price = fields.Float(
        "Best offer",
        compute="_compute_best_price",
    )

    @api.depends("garden_area", "living_area_sqm")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.garden_area + record.living_area_sqm

    @api.depends("offers_ids.price")
    def _compute_best_price(self):
        for record in self:
            prices = record.offers_ids.mapped("price")
            record.best_price = max(prices, default=0.0)

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
            return {
                "warning": {
                    "title": ("Warning"),
                    "message": (
                        "The garden area was set to 10 and orientation to north"
                    ),
                },
            }
        self.garden_area = None
        self.garden_orientation = None
        return None

    def action_sold(self):
        for record in self:
            if record.status == "cancelled":
                raise UserError("Cancelled properties cannot be sold!")
            record.status = "sold"

        return {
            "effect": {
                "fadeout": "slow",
                "message": "The property got sold! Congrats !",
                "img_url": "/web/static/src/img/smile.svg",
                "type": "rainbow_man",
            },
        }

    def action_cancel(self):
        for record in self:
            if record.status == "sold":
                raise UserError("Sold properties cannot be cancelled !")
        record.status = "cancelled"
        return True
