from markupsafe import Markup
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(required=True)
    description = fields.Text()
    expected_price = fields.Float(required=True, tracking=True)
    selling_price = fields.Float(readonly=True, copy=False, tracking=True)
    living_area = fields.Integer(string="Living Area(sqm)")
    postcode = fields.Char()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer(string="Garden Area(sqm)")
    date_availability = fields.Date(
        default=lambda self: fields.Date.add(fields.Date.today(), months=3),
        copy=False,
        string="Available From"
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
        tracking=True,
        default='new',
        required=True,
        copy=False,
    )
    property_tag_ids = fields.Many2many(comodel_name="estate.property.tag")
    property_type_id = fields.Many2one(comodel_name="estate.property.type")
    buyer_id = fields.Many2one(comodel_name="res.partner", copy=False, tracking=True)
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
    best_price = fields.Float(compute="_compute_best_price", store=True)
    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)', 'Expected price must be strictly positive.')
    _check_selling_price = models.Constraint(
        'CHECK(selling_price >= 0)', 'Selling price must be positive.')
    color = fields.Integer(string="Color", default=3)

    @api.constrains("selling_price", "expected_price")
    def _checking_selling_price(self):
        for record in self:
            if (
                not float_is_zero(record.selling_price, precision_digits=2)
                and float_compare(record.selling_price, 0.9 * record.expected_price, precision_digits=2) < 0
            ):
                raise ValidationError(
                    "The selling price must be at least 90% of the expected price."
                )

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for property in self:
            property.total_area = property.living_area + property.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for property in self:
            property.best_price = max(
                property.offer_ids.mapped('price'), default=0)

    @api.model_create_multi
    def create(self, vals_list):
        properties = super().create(vals_list)
        for prop in properties:
            buyer_name = prop.buyer_id.name or "Not assigned"
            seller_name = prop.salesperson_id.name or "Not assigned"

            message = Markup(
                f"Property <b>{prop.name}</b> has been created. <br/>"
                f"<b>Buyer:</b> {buyer_name}"
                f"<b> Seller:<b> {seller_name}"
            )
            prop.message_post(
                body=message,
                message_type='notification',
                subtype_xmlid='mail.mt_note'
            )
            return properties

    def write(self, vals):
        res = super().write(vals)
        if vals.get('buyer_id'):
            for property in self:
                if property.buyer_id:
                    message = Markup(
                        f"<b>Buyer Assigned: </b> {property.buyer_id.name}"
                    )
                    property.message_post(
                        body=message,
                        message_type='notification',
                        subtype_xmlid='mail.mt_note'
                    )
        return res

    @api.ondelete(at_uninstall=False)
    def unlink_property(self):
        for property in self:
            if property.state not in ['new', 'canceled']:
                raise UserError(
                    "Only New and Canceled properties can be deleted.")

    @api.onchange("garden")
    def _onchange_garden(self):
        for property in self:
            if property.garden:
                property.garden_area = 10
                property.garden_orientation = 'north'
            else:
                property.garden_area = 0
                property.garden_orientation = False

    def action_sold(self):
        for record in self:
            if record.state == 'canceled':
                raise UserError("Canceled properties cannot be sold.")
            elif record.state not in ['offer_accepted']:
                raise UserError(
                    "A property cannot be sold unless an offer has been accepted.")
            record.state = 'sold'

        return {
            'effect': {
                'fadeout': 'slow',
                'message': 'Congratulations, you just sold this property!.',
                'type': 'rainbow_man'

            }
        }

    def action_cancel(self):
        for record in self:
            if record.state == 'sold':
                raise UserError("Sold properties cannot be canceled")
            record.state = 'canceled'
