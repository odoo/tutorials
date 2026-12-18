from odoo import api, exceptions, fields, models
from odoo.tools import date_utils
from odoo.tools.float_utils import float_compare


class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Estate Property'
    _order = 'id desc'

    _check_expected_price_positive = models.Constraint(
        'CHECK(expected_price > 0)',
        'The expected price must be strictly positive.',
    )

    name = fields.Char(string='Title', required=True)
    description = fields.Text(string='Description')
    postcode = fields.Char(string='Postcode')
    date_availability = fields.Date(string='Available From', copy=False, default=date_utils.add(fields.Date.today(), months=3))
    expected_price = fields.Float(string='Expected Price', required=True)
    selling_price = fields.Float(string='Selling Price', readonly=True, copy=False)
    bedrooms = fields.Integer(string='Bedrooms', default=2)
    living_area = fields.Integer(string='Living Area (sqm)')
    facades = fields.Integer(string='Facades')
    garage = fields.Boolean(string='Garage')
    garden = fields.Boolean(string='Garden')
    garden_area = fields.Integer(string='Garden Area (sqm)')
    garden_orientation = fields.Selection(
        string='Garden Orientation',
        selection=[('north', 'North'), ('south', 'South'), ('east', 'East'), ('west', 'West')],
        help='Garden orientation is used to define the garden orientation in reference to the property',
    )

    active = fields.Boolean(default=True)
    state = fields.Selection(
        selection=[
            ('new', 'New'),
            ('offer_received', 'Offer Received'),
            ('offer_accepted', 'Offer Accepted'),
            ('sold', 'Sold'),
            ('cancelled', 'Cancelled'),
        ],
        default='new',
        string="Status",
        required=True,
        copy=False,
    )

    property_type_id = fields.Many2one('estate.property.type', string='Property Type', required=True)
    buyer_id = fields.Many2one('res.partner', string='Buyer', copy=False, readonly=True)
    salesperson_id = fields.Many2one('res.users', string='Salesperson', default=lambda self: self.env.user)
    tag_ids = fields.Many2many('estate.property.tag', string='Tags')
    offer_ids = fields.One2many('estate.property.offer', 'property_id', string='Offers')

    total_area = fields.Float(compute='_compute_total_area', string='Total Area (sqm)')
    best_price = fields.Float(compute='_compute_best_price', string='Best Offer')

    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends('offer_ids')
    def _compute_best_price(self):
        for record in self:
            record.best_price = max([*record.offer_ids.mapped('price'), 0])

    @api.onchange('garden')
    def _onchange_garden(self):
        self.garden_area = 10 if self.garden else 0
        self.garden_orientation = 'north' if self.garden else False

    @api.onchange('offer_ids')
    def _onchange_check_offer_amount(self):
        if not any(self.offer_ids) and self.state == 'offer_received':
            self.state = 'new'

    @api.constrains('expected_price')
    def _check_expected_compared_to_selling(self):
        for record in self:
            if (
                any(filter(lambda offer: offer.status == 'accepted', record.offer_ids)) and
                float_compare(record.selling_price, record.expected_price * 0.9, 2) == -1
            ):
                msg = 'The selling price must be at least 90% of the expected price.'
                raise exceptions.ValidationError(msg)

    @api.ondelete(at_uninstall=False)
    def _on_delete(self):
        for record in self:
            if not record.state in ['new', 'cancelled']:
                msg = 'It\'s only possible to delete a new or cancelled property.'
                raise exceptions.UserError(msg)

    def action_set_cancelled_state(self):
        for record in self:
            if record.state == 'sold':
                raise exceptions.UserError('Sold properties cannot be cancelled.\nProperty name: ' + record.name)
            record.state = 'cancelled'
        return True

    def action_set_sold_state(self):
        for record in self:
            if record.state == 'cancelled':
                raise exceptions.UserError('Cancelled properties cannot be sold.\nProperty name: ' + record.name)
            record.state = 'sold'
        return True
