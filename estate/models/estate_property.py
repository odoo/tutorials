from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"

    name = fields.Char(required=True)
    description = fields.Text()
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    living_area = fields.Integer()
    postcode = fields.Char()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    date_availability = fields.Date(
        default=lambda self: fields.Date.add(fields.Date.today(), months=3),
        copy=False,
    )
    garden_orientation = fields.Selection(
        selection=[
            ('north', "North"),
            ('south', "South"),
            ('east', "East"),
            ('west', "West"),
        ],
    )
    bedrooms = fields.Integer(default=2)
    active = fields.Boolean(default=True)
    state = fields.Selection(
        selection=[
            ('new', "New"),
            ('offer_received', "Offer Received"),
            ('offer_accepted', "Offer Accepted"),
            ('sold', "Sold"),
            ('canceled', "Canceled"),
        ],
        default='new',
        required=True,
        copy=False,
    )
    property_tag_ids = fields.Many2many(comodel_name="estate.property.tags")
    property_type_id = fields.Many2one(comodel_name="estate.property.type")
    buyer_id = fields.Many2one(comodel_name="res.partner", copy=False)
    salesperson_id = fields.Many2one(
        comodel_name="res.users",
        string="Salesperson",
        required=True,
        default=lambda self: self.env.user,
    )
    offer_ids = fields.One2many(
        comodel_name="estate.property.offer", inverse_name="property_id"
    )
    total_area = fields.Integer(compute="_compute_total_area")
    best_price = fields.Integer(compute="_compute_best_price", store=True)
    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)', 'Expected price must be strictly positive.')
    _check_selling_price = models.Constraint(
        'CHECK(selling_price >= 0)', 'Selling price must be positive.')

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for i in self:
            i.total_area = i.living_area + i.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for p in self:
            p.best_price = max(p.offer_ids.mapped('price'), default=0)

    @api.onchange("garden")
    def _onchange_garden(self):
        for p in self:
            if p.garden:
                p.garden_area = 10
                p.garden_orientation = 'north'
            else:
                p.garden_area = 0
                p.garden_orientation = False

    def action_sold(self):
        for state in self:
            if state.state == 'canceled':
                raise UserError("Canceled properties cannot be sold.")
            state.state = 'sold'

    def action_cancel(self):
        for state in self:
            if state.state == 'sold':
                raise UserError("Sold properties cannot be canceled")
            state.state = 'canceled'

    @api.constrains("selling_price", "expected_price")
    def check_selling_price(self):
        for record in self:
            if (
                not float_is_zero(record.selling_price, precision_digits=2)
                and float_compare(record.selling_price, 0.9 * record.expected_price, precision_digits=2) < 0
            ):
                raise ValidationError(
                    "The selling price must be at least 90% of the expected price."
                )
