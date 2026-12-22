from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(copy=False, default=lambda self: fields.Date.today() + relativedelta(months=3))
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    best_price = fields.Float(compute='_compute_best_price')
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
    ])
    active = fields.Boolean(default=True)
    state = fields.Selection([
        ('new', 'New'),
        ('offer_received', 'Offer Received'),
        ('offer_accepted', 'Offer Accepted'),
        ('sold', 'Sold'),
        ('canceled', 'Canceled'),
    ], default='new', required=True, copy=False)
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    buyer_id = fields.Many2one('res.partner', string='Buyer', copy=False)
    salesperson_id = fields.Many2one('res.users', string='Salesperson', index=True, default=lambda self: self.env.user)
    tag_ids = fields.Many2many('estate.property.tag', string='Tags')
    offer_ids = fields.One2many('estate.property.offer', 'property_id', string='Offers')
    total_area = fields.Integer(compute='_compute_total_area')

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_canceled(self):
        if any(state not in ("new", "canceled") for state in self.mapped("state")):
            raise UserError(
                self.env._("You can only delete properties that are new or canceled."),
            )

    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends('offer_ids.price')
    def _compute_best_price(self):
        for record in self:
            record.best_price = max(record.offer_ids.mapped('price'), default=0.0)

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = False

    def action_set_canceled(self):
        if "sold" in self.mapped("state"):
            raise UserError(self.env._("You cannot cancel a sold property."))
        self.state = "canceled"

    def action_set_sold(self):
        for record in self:
            if record.state == "canceled":
                raise UserError(self.env._("You cannot sell a canceled property."))
            if not any(offer.status == "accepted" for offer in record.offer_ids):
                raise UserError(self.env._("You cannot sell a property with no accepted offers."))
        self.state = "sold"

    _check_strictly_positive_expected_price = models.Constraint(
    'CHECK(expected_price > 0)',
    'The expected price of a property should be a strictly positive value.',
    )

    _check_positive_selling_price = models.Constraint(
    'CHECK(selling_price >= 0)',
    'The selling price of a property should be a positive value.',
    )

    @api.constrains('selling_price', 'expected_price')
    def _check_prices(self):
        for record in self:
            if float_is_zero(record.selling_price, precision_digits=2):
                continue
            if float_compare(record.selling_price, record.expected_price * 0.9, precision_digits=2) == -1:
                raise ValidationError(self.env._(
                        "The selling price cannot be lower than 90% of the expected price."))
