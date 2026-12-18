import datetime as dt

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property Base Model"
    _order = "id desc"

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()

    # Compute date with more months
    months_to_add = 3
    date = dt.date.today()

    total_months = date.month - 1 + months_to_add
    new_month = total_months % 12 + 1
    year = date.year + (total_months // 12)

    date_availability = fields.Date(
        default=dt.date(year, new_month, date.day),
        copy=False,
        string="Available From",
    )

    expected_price = fields.Float(required=True, string="Expected Price")
    selling_price = fields.Float(readonly=True, copy=False, string="Selling Price")
    bedrooms = fields.Integer(default=2, string="Number of Bedrooms")
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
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
        help="Orientation of the garden",
    )

    active = fields.Boolean(default=True, string="Is Active")
    state = fields.Selection(
        required=True,
        string="Status",
        selection=[
            ("new", "New"),
            ("offer received", "Offer Received"),
            ("offer accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        help="The state of the offer",
        readonly=True,
        default="new",
    )

    # CHAPTER 7 ----------------------------------------------------------------

    # Many2one
    property_type_id = fields.Many2one(
        "estate.property.type",
        string="Property Type",
    )  # CHAPTER 11
    # property_type_name = fields.Char(related='property_type_id.name', readonly=False, string='Property Type')
    salesperson_id = fields.Many2one(
        "res.users",
        string="Salesperson",
        default=lambda self: self.env.user,
    )
    buyer_id = fields.Many2one("res.partner", string="Buyer")

    # Many2many
    tag_ids = fields.Many2many("estate.property.tag")

    # One2many
    # Because a One2many is a virtual relationship, there must be a Many2one field defined in the comodel.
    offer_ids = fields.One2many("estate.property.offer", "property_id")

    # CHAPTER 8 ----------------------------------------------------------------

    total_area = fields.Integer(
        compute="_compute_total_area",
        string="Total Area (sqm)",
    )

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    best_price = fields.Float(compute="_compute_best_price")

    @api.depends("offer_ids")
    def _compute_best_price(self):
        for record in self:
            record.best_price = (
                max(record.offer_ids.mapped("price")) if record.offer_ids else 0
            )

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = False
            # return {'warning': {
            #    'title': _("Warning"),
            #    'message': ('This option is not supported for Authorize.net')}}

    # CHAPTER 9 ----------------------------------------------------------------

    def action_set_sold_state(self):
        for record in self:
            if record.state == "cancel":
                raise UserError(_("Cannot sell a cancelled property!"))
            record.state = "sold"
        return True

    def action_set_cancel_state(self):
        for record in self:
            if record.state == "sold":
                raise UserError(_("Cannot cancel a sold property!"))
            record.state = "cancelled"
        return True

    # CHAPTER 10 ---------------------------------------------------------------

    _check_expected_price = models.Constraint(
        "CHECK(expected_price > 0.0)",
        "The Expected Price must be higher than zero!",
    )

    _check_selling_price = models.Constraint(
        "CHECK(selling_price >= 0.0)",
        "The Selling Price must be higher than zero!",
    )

    @api.constrains("selling_price")
    def _check_selling_price(self):
        for record in self:
            if (
                not float_is_zero(record.selling_price, precision_digits=2)
                and float_compare(
                    record.selling_price,
                    record.expected_price * 0.9,
                    precision_rounding=2,
                )
                <= 0
            ):
                return ValidationError(
                    "Selling Price must be higher than 90% of Selling price",
                )
        return True

    # CHAPTER 12 ---------------------------------------------------------------

    @api.ondelete(at_uninstall=False)
    def _unlink_except_active_state(self):
        for record in self:
            if record.state not in ("new", "cancelled"):
                raise UserError(_("Cannot delete an active Property!"))
