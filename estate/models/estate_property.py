from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"

    name = fields.Char("Title", required=True)
    description = fields.Text("Description")
    postcode = fields.Char("Postcode")
    full_address = fields.Char("Address")
    date_availability = fields.Date(
        "Available from",
        copy=False,
        default=lambda self: fields.Date.add(fields.Date.today(), months=3),
        # default=(fields.Date.today() + relativedelta(months=+3)),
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

    total_area = fields.Float(compute="_compute_total_area")

    best_price = fields.Float(
        "Best offer",
        compute="_compute_best_price",
    )

    property_type_id = fields.Many2one(
        string="Property type",
        comodel_name="estate.property.type",
    )

    salesperson_id = fields.Many2one(
        string="Sales person",
        comodel_name="res.users",
        default=lambda self: self.env.user,
    )

    buyer_id = fields.Many2one(
        string="Buyer",
        comodel_name="res.partner",
        copy="False",
    )

    tag_ids = fields.Many2many(
        string="Tags",
        comodel_name="estate.property.tag",
    )

    offer_ids = fields.One2many(
        string="Offers",
        comodel_name="estate.property.offer",
        inverse_name="property_id",
    )

    _check_expected_price = models.Constraint(
        "CHECK(expected_price > 0)",
        "Expected price should be positive!",
    )
    _check_selling_price = models.Constraint(
        "CHECK(selling_price >= 0)",
        "Selling price should be positive!",
    )

    @api.depends("name", "postcode", "property_type_id")
    def _compute_display_name(self):
        for record in self:
            parts = [
                str(t)
                for t in [
                    record.name,
                    record.postcode,
                    record.property_type_id.name,
                    # record.expected_price,
                ]
                if t
            ]

            record.display_name = " - ".join(parts)

    @api.depends("garden_area", "living_area_sqm")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.garden_area + record.living_area_sqm

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            prices = record.offer_ids.mapped("price")
            record.best_price = max(prices, default=0.0)

    @api.constrains("expected_price", "selling_price")
    def _check_price(self):
        for record in self:
            selling_price = record.selling_price
            expected_price = record.expected_price
            if float_is_zero(selling_price, precision_rounding=0.01):
                continue
            if (
                float_compare(
                    selling_price,
                    expected_price * 0.9,
                    precision_rounding=0.01,
                )
                < 0
            ):
                error = "The offer price should be at least 90%  of the expected price!"
                raise ValidationError(error)
        return True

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

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_cancelled(self):
        if any(prop.status not in ["new", "cancelled"] for prop in self):
            raise UserError("Only new or cancelled properties can be deleted!")

    def action_sold(self):
        self.ensure_one()
        if self.status == "cancelled":
            raise UserError("Cancelled properties cannot be sold!")

        offers_status = self.offer_ids.mapped("status")
        not_having_accepted = not any(
            offer_status == "accepted" for offer_status in offers_status
        )
        if not_having_accepted:
            raise UserError("You cannot sell a property not having an accepted offer!")

        self.status = "sold"

        return {
            "effect": {
                "fadeout": "slow",
                "message": "The property got sold! Congrats !",
                "img_url": "/web/static/src/img/smile.svg",
                "type": "rainbow_man",
            },
        }

    def action_cancel(self):
        self.ensure_one()
        for record in self:
            if record.status == "sold":
                raise UserError("Sold properties cannot be cancelled !")
            record.status = "cancelled"
        return True

    def action_offer_received(self):
        self.ensure_one()
        for record in self:
            if record.status == "new":
                record.status = "offer_received"
