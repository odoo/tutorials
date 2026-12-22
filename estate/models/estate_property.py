from dateutil import relativedelta

from odoo import api, exceptions, fields, models
from odoo.tools import float_is_zero
from odoo.tools.float_utils import float_compare


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _log_access = True
    _order = "id desc"

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        copy=False,
        default=lambda self: (
            fields.Date.today() + relativedelta.relativedelta(months=3)
        ),
    )
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(copy=False, readonly=True)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(
        string="Garden Orientation",
        selection=[("n", "North"), ("s", "South"), ("w", "West"), ("e", "East")],
        help="used to separate property by the garden orientation",
    )
    active = fields.Boolean(default=True)
    state = fields.Selection(
        required=True,
        copy=False,
        default="new",
        selection=[
            ("new", "New"),
            ("offer", "Offer Received"),
            ("accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("canceled", "Canceled"),
        ],
    )
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    buyer_id = fields.Many2one("res.partner", string="Buyer", copy=False)
    salesperson_id = fields.Many2one(
        "res.users", string="Salesperson", default=lambda self: self.env.user
    )
    property_tag_ids = fields.Many2many("estate.property.tag", string="Tags")
    offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")
    total_area = fields.Integer(compute="_compute_total_area")
    best_price = fields.Float(compute="_compute_best_price")

    _expected_price_check = models.Constraint(
        "CHECK(expected_price > 0)", "The Expected Price should be strictly positive."
    )

    _selling_proce_check = models.Constraint(
        "CHECK(selling_price >= 0)", "The Selling Price should be positive."
    )

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "n"
        else:
            self.garden_area = 0
            self.garden_orientation = None

    @api.depends("garden_area", "living_area")
    def _compute_total_area(self):
        for rec in self:
            rec.total_area = rec.garden_area + rec.living_area

    @api.depends("offer_ids", "offer_ids.price")
    def _compute_best_price(self):
        for rec in self:
            if not rec.offer_ids:
                rec.best_price = 0.0
                continue
            rec.best_price = max(rec.offer_ids.mapped(lambda rec: rec.price))

    def action_estate_property_accept(self):
        for rec in self:
            for offer in rec.offer_ids:
                if offer.status == "acc":
                    break
            else:  # in case this loop is not breaked early, meaning no offer was accepted
                raise exceptions.UserError(
                    self.env._(
                        "This property has no accepted offer and can't be accepted"
                    )
                )
            if rec.state != "canceled":
                rec.state = "sold"
            else:
                raise exceptions.UserError(
                    self.env._("Canceled properties cannot be sold")
                )

    def action_estate_property_cancel(self):
        for rec in self:
            if rec.state != "sold":
                rec.state = "canceled"
            else:
                raise exceptions.UserError(
                    self.env._("Sold properties cannot be canceled")
                )

    @api.constrains("selling_price", "expected_price")
    def _check_selling_price(self):
        for rec in self:
            if (
                not float_is_zero(rec.selling_price, 5)
                and float_compare(rec.selling_price, rec.expected_price * 0.9, 5) == -1
            ):
                raise exceptions.ValidationError(
                    self.env._(
                        "The selling price must be higher than 90% of the expected price"
                    )
                )

    @api.ondelete(at_uninstall=False)
    def _delete_except_not_canceled_or_new(self):
        for rec in self:
            if rec.state not in ["new", "canceled"]:
                raise exceptions.UserError(
                    self.env._("One of the record is not in new or cancelled state")
                )
