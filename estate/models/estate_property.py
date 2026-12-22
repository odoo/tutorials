from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Real Estate Properties'
    _order = 'id desc'

    name = fields.Char('Title', required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        'Available From',
        default=fields.Date.add(
            fields.Date.today(), month=+3),
        copy=False)
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer('Living Area (sqm)')
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(
        selection=[('north', 'North'),
            ('east', 'East'),
            ('south', 'South'),
            ('west', 'West')])
    active = fields.Boolean(default=True)
    state = fields.Selection(
        selection=[('new', 'New'),
            ('offer_received', 'Offer Received'),
            ('offer_accepted', 'Offer Accepted'),
            ('sold', 'Sold'),
            ('cancelled', 'Cancelled')],
        default='new')

    total_area = fields.Integer('Total Area (sqm)', compute='_compute_total_area')
    best_price = fields.Float(compute='_compute_best_price')

    property_type_id = fields.Many2one('estate.property.type')
    salesman_id = fields.Many2one('res.users', default=lambda self: self.env.user)
    buyer_id = fields.Many2one('res.partner')
    property_tag_ids = fields.Many2many('estate.property.tag', string='Tags')
    property_offer_ids = fields.One2many('estate.property.offer', 'property_id')

    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends('property_offer_ids')
    def _compute_best_price(self):
        self.best_price = 0.0
        if self.property_offer_ids:
            self.best_price = max(self.property_offer_ids.mapped('price'))

    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)',
        'The expected price must be strictly positive',
    )

    _check_selling_price = models.Constraint(
        'CHECK(selling_price >= 0)',
        'The selling price must be positive',
    )

    @api.constrains('selling_price')
    def _check_sell_price_percentage(self):
        for record in self:
            if not float_is_zero(record.selling_price, precision_digits=2) and float_compare(record.selling_price, (record.expected_price * 0.90), precision_digits=2) == -1:
                err = 'The selling price must be at least 90% of the expected price! You must reduce the expected price if you want to accept this offer'
                raise ValidationError(err)

    @api.onchange('garden')
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = 'north'
        else:
            self.garden_area = 0
            self.garden_orientation = None

    @api.ondelete(at_uninstall=False)
    def _on_delete(self):
        for record in self:
            if record.state not in {'new', 'cancelled'}:
                err = 'Can only delete new or cancelled properties'
                raise UserError(err)

    def action_set_cancelled(self):
        if self.state == 'sold':
            err = 'Sold properties cannot be cancelled.'
            raise UserError(err)
        self.state = 'cancelled'

    def action_set_sold(self):
        if self.state == 'cancelled':
            err = 'Cancelled properties cannot be sold.'
            raise UserError(err)
        if 'yes' not in self.property_offer_ids.mapped('status'):
            err = 'Property must have an accepted offer before it can be sold.'
            raise UserError(err)
        self.state = 'sold'
