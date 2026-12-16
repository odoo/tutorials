from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare, float_is_zero
from odoo.tools.translate import _


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Real Estate Property"
    _order = "id desc"
    _check_company_auto = True

    name = fields.Char(
        string="Property Title",
        required=True,
        help="Enter the Name of the property",
        index="trigram",
        translate=True
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )
    description = fields.Text(string="Description")
    postcode = fields.Char(string="Postcode")
    date_availability = fields.Date(
        index="btree",
        string="Available From",
        copy=False,
        default=lambda self: fields.Date.today() + relativedelta(months=3),
    )
    expected_price = fields.Float(required=True, string="Expected Price")
    selling_price = fields.Float(readonly=True, copy=False, string="Selling Price")
    bedrooms = fields.Integer(default=2, string="Bedrooms")
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer(string="Facades")
    garage = fields.Boolean(string="Garage")
    garden = fields.Boolean(string="Garden")
    garden_area = fields.Integer(string="Garden Area (sqm)")
    garden_orientation = fields.Selection(
        [
            ('north', "North"),
            ('south', "South"),
            ('east', "East"),
            ('west', "West"),
        ],
        string="Garden Orientation",
    )
    active = fields.Boolean(default=True, string="Active")
    state = fields.Selection(
        [
            ('new', "New"),
            ('offer_received', "Offer Received"),
            ('offer_accepted', "Offer Accepted"),
            ('sold', "Sold"),
            ('cancelled', "Cancelled"),
        ],
        string="State",
        required=True,
        copy=False,
        default="new",
    )
    property_type_id = fields.Many2one(
        comodel_name="estate.property.type",
        string="Property Type",
    )
    tag_ids = fields.Many2many(
        comodel_name="estate.property.tag",
        string="Property Tag",
        relation="estate_property_tag_rel",
        column1='estate_property_ids',
        column2="estate_property_tag_ids",
    )
    salesperson_id = fields.Many2one(
        'res.users',
        string="Salesperson",
        default=lambda self: self.env.user,
        check_company=True
    )
    buyer_id = fields.Many2one(
        'res.partner',
        string="Buyer",
        copy=False,
        check_company=True,
    )
    offer_ids = fields.One2many(
        "estate.property.offer",
        "property_id",
        string="Property Offers",
    )
    total_area = fields.Float(compute="_compute_total_area", string="Total Area (sqm)")
    best_price = fields.Float(compute="_compute_best_price", string="Best Price")

    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)',
        'Expected Price must be strictly positive',
    )
    _check_selling_price_positive = models.Constraint(
        'CHECK(selling_price >= 0)',
        'Selling price must be strictly positive',
    )

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            prices = record.offer_ids.mapped("price")
            record.best_price = max(prices, default=0.0)

    @api.constrains("expected_price", "selling_price")
    def _check_selling_price(self):
        for record in self:
            if float_is_zero(record.selling_price, precision_digits=2):
                continue

            minimum_price = record.expected_price * 0.9
            result = float_compare(
                record.selling_price,
                minimum_price,
                precision_digits=2,
            )
            if result == -1:
                raise ValidationError(_("The Selling Price should 90% of the Expected Price"))

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = False

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_cancelled(self):
        for record in self:
            if record.state not in ['new', 'cancelled']:
                raise UserError(_("Only new or cancelled properties can be deleted"))

    def action_to_sold(self):
        self.ensure_one()
        if self.state == "cancelled":
            raise UserError(_("A cancelled property cannot be sold"))
        if self.state != "offer_accepted":
            raise UserError(_("You can only sell a property after an offer has been accepted."))
        self.state = "sold"

    def action_to_cancel(self):
        self.ensure_one()
        if self.state == "sold":
            raise UserError(_("A sold property cannot be cancelled"))
        if self.state == "cancelled":
            raise UserError(_("Property is already cancelled"))
        self.state = "cancelled"

    def _cron_refuse_expired_offers(self):
        properties = self.env["estate.property"].search(
            ['&', ('offer_ids.date_deadline', '=', fields.Date.today()), ('offer_ids.status', '=', False)]
        )
        properties.offer_ids.status = "refused"
