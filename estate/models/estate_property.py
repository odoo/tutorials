from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError, UserError
from odoo.tools.float_utils import float_compare


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "ESTATE property"
    _order = "id desc"

    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id, required=True)
    name = fields.Char(required=True)
    property_type = fields.Many2one("estate.property.type", string="Type", required=True)
    description = fields.Char()
    postcode = fields.Char()
    date_availability = fields.Date(copy=False, default=lambda self: fields.Date.today() + relativedelta(months=3))
    expected_price = fields.Monetary(currency_field='currency_id', required=True)
    best_price = fields.Monetary(currency_field='currency_id', compute="_compute_best_price")
    selling_price = fields.Monetary(currency_field='currency_id', readonly=True)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Float()
    facades = fields.Integer()
    garage = fields.Boolean(default=False)
    garden = fields.Boolean(default=False)
    garden_area = fields.Float()
    garden_orientation = fields.Selection([('n', 'N'), ('s', 'S'), ('w', 'W'), ('e', 'E')])
    total_area = fields.Integer(compute="_compute_area")
    active = fields.Boolean(default=True)
    state = fields.Selection([('new', 'New'), ('offer_received', 'Offer received'), ('accepted', 'Accepted'), ('sold', 'Sold'), ('cancelled', 'Cancelled')], default='new', required=True, string="Status")
    user_id = fields.Many2one('res.users', string='Salesperson', index=True, default=lambda self: self.env.user)
    partner_id = fields.Many2one('res.partner', string='Buyer', index=True)
    tag_ids = fields.Many2many('estate.property.tag', string="Tags")
    offer_ids = fields.One2many('estate.property.offer', "property_id", string="Offers")

    _check_positive_expected_price = models.Constraint(
        'CHECK(expected_price >=0)',
        'Expected price must be positive'
    )

    _check_positive_selling_price = models.Constraint(
        'CHECK(selling_price >=0)',
        'Selling price must be positive'
    )

    @api.constrains('selling_price', 'expected_price')
    def _check_90percent_selling_price(self):
        for record in self.filtered("selling_price"):
            if float_compare(record.selling_price,
                             record.expected_price * 0.9,
                             precision_rounding=record.currency_id.rounding,
                             ) < 0:
                raise ValidationError(
                    "The selling price cannot be lower than 90% of the expected price."
                )

    @api.depends("living_area", "garden_area")
    def _compute_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            record.best_price = max(record.offer_ids.mapped("price"), default=0.0)

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = 'n'
        else:
            self.garden_area = 0
            self.garden_orientation = False

    def action_set_sold(self):
        for record in self:
            if record.state == 'cancelled':
                raise UserError(self.env._("Cannot sell a cancelled property"))
            if not record.offer_ids.filtered(lambda offer: offer.state == 'accepted'):
                raise UserError(self.env._("You should have an accepted offer to sell a property. "))
            else:
                record.state = "sold"

    def action_set_cancelled(self):
        for record in self:
            if record.state == 'sold':
                raise UserError(self.env._("Cannot cancell a sold property"))
            else:
                record.state = "cancelled"

    @api.ondelete(at_uninstall=False)
    def _unlink_if_not_new_or_cancelled(self):
        if any(record.state not in ['new', 'cancelled'] for record in self):
            raise UserError("Can't delete a new or cancelled property")
