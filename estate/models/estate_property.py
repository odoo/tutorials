from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"

    _expected_price_positive = models.Constraint(
        "CHECK(expected_price > 0)",
        "The expected price must be strictly positive.",
    )
    _selling_price_non_negative = models.Constraint(
        "CHECK(selling_price >= 0)",
        "The selling price cannot be negative.",
    )

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        string="Available From",
        copy=False,
        default=lambda self: fields.Date.add(fields.Date.today(), months=3),
    )
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer(string="Garden Area (sqm)")
    garden_orientation = fields.Selection(
        selection=[
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ],
    )
    active = fields.Boolean(default=True)
    state = fields.Selection(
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

    property_type_id = fields.Many2one(
        "estate.property.type", string="Property Type"
    )

    buyer_id = fields.Many2one("res.partner", string="Buyer", copy=False)

    salesperson_id = fields.Many2one(
        "res.users", string="Salesperson", default=lambda self: self.env.user
    )

    tag_ids = fields.Many2many(
        "estate.property.tag", string="Tags"
    )

    offer_ids = fields.One2many(
        "estate.property.offer", "property_id", string="Offers"
    )
    total_area = fields.Integer(
        string="Total Area (sqm)",
        compute="_compute_total_area",
    )
    best_price = fields.Float(compute="_compute_best_price", string="Best Offer")

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for property_record in self:
            property_record.total_area = (
                property_record.living_area + property_record.garden_area
            )

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for property_record in self:
            property_record.best_price = max(
                property_record.offer_ids.mapped("price"), default=0.0
            )

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = False

    @api.constrains("selling_price", "expected_price")
    def _check_selling_price(self):
        for property_record in self:
            if float_is_zero(property_record.selling_price, precision_digits=2):
                continue
            minimum_price = property_record.expected_price * 0.9
            if (
                float_compare(
                    property_record.selling_price,
                    minimum_price,
                    precision_digits=2,
                )
                < 0
            ):
                raise ValidationError(
                    _(
                        "The selling price cannot be lower than 90% "
                        "of the expected price."
                    )
                )

    @api.ondelete(at_uninstall=False)
    def _unlink_if_not_new_or_cancelled(self):
        if any(
            property_record.state not in ("new", "cancelled")
            for property_record in self
        ):
            raise UserError(
                _("Only new or cancelled properties can be deleted.")
            )

    def action_sold(self):
        for property_record in self:
            if property_record.state == "cancelled":
                raise UserError(_("A cancelled property cannot be sold."))
            property_record.state = "sold"
        return True

    def action_cancel(self):
        for property_record in self:
            if property_record.state == "sold":
                raise UserError(_("A sold property cannot be cancelled."))
            property_record.state = "cancelled"
        return True
