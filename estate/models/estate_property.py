import logging
from operator import eq, ge, gt, le, lt, ne
from random import randint

from markupsafe import Markup

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare, float_is_zero


_logger = logging.getLogger(__name__)


class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Real Estate Property'
    _order = "id desc"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    def _get_default_color(self):
        return randint(1, 11)

    name = fields.Char(required=True, string="Title")
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        copy=False,
        default=fields.Date.today,
        string="Available From"
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        default=lambda self: self.env.company.currency_id,
        required=True
    )
    expected_price = fields.Monetary(
        required=True,
        tracking=True
    )
    selling_price = fields.Monetary(
        readonly=True,
        copy=False,
        tracking=True
    )
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer(string="Garden Area (sqm)")
    garden_orientation = fields.Selection(
        selection=[
            ('north', "North"),
            ('south', "South"),
            ('east', "East"),
            ('west', "West")
        ]
    )
    active = fields.Boolean(default=True)
    state = fields.Selection(
        copy=False,
        default='new',
        selection=[
            ('new', "New"),
            ('offer_received', "Offer Received"),
            ('offer_accepted', "Offer Accepted"),
            ('sold', "Sold"),
            ('cancelled', "Cancelled")
        ],
        tracking=True,
        string="Status"
    )
    color = fields.Integer(default=_get_default_color)
    property_type_id = fields.Many2one(
        comodel_name="estate.property.type"
    )
    buyer_id = fields.Many2one(
        copy=False,
        comodel_name="res.partner",
        string="Buyer"
    )
    salesperson_id = fields.Many2one(
        copy=False,
        comodel_name="res.users",
        default=lambda self: self.env.user,
        string="Salesperson",
        tracking=True
    )
    tag_ids = fields.Many2many(
        comodel_name="estate.property.tag",
        string="Tags"
    )
    offer_ids = fields.One2many(
        comodel_name="estate.property.offer",
        inverse_name="property_id",
        string="Offers"
    )
    total_area = fields.Integer(
        compute="_compute_total_area",
        string="Total Area (sqm)"
    )
    best_price = fields.Monetary(
        compute="_compute_best_price",
        string="Best Offer",
        search="_search_best_price"
    )
    maintenance_ids = fields.One2many(
        comodel_name="estate.property.maintenance",
        inverse_name="property_id"
    )
    total_maintenance_cost = fields.Float(
        compute="_compute_total_maintenance_cost"
    )
    active_maintenance_request_count = fields.Integer(
        string="Maintenance Count",
        compute="_compute_active_maintenance_request_count"
    )

    _check_expected_price = models.Constraint(
        "CHECK(expected_price > 0)",
        "Expected price must be strictly positive."
    )

    _check_selling_price = models.Constraint(
        "CHECK(selling_price >= 0)",
        "Selling price must be positive."
    )

    @api.depends("garden_area", "living_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.garden_area + record.living_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            record.best_price = max(record.offer_ids.mapped('price'), default=0.0)

    def _search_best_price(self, operator, value):
        if operator not in ["=", ">", "<", "!=", ">=", "<="]:
            raise NotImplementedError(f"Unsupported Operator {operator}")
        ops = {
            "=": eq,
            ">": gt,
            "<": lt,
            "!=": ne,
            ">=": ge,
            "<=": le
        }
        props = self.search([]).filtered(
            lambda prop: ops[operator](
                prop.best_price,
                value
            )
        )
        return [('id', 'in', props.ids)]

    @api.depends("maintenance_ids.state", "maintenance_ids.actual_cost")
    def _compute_total_maintenance_cost(self):
        for record in self:
            record.total_maintenance_cost = sum(
                req.actual_cost for req in record.maintenance_ids if req.state == 'done'
            )

    @api.depends("maintenance_ids.state")
    def _compute_active_maintenance_request_count(self):
        for record in self:
            record.active_maintenance_request_count = len(
                record.maintenance_ids.filtered(lambda req: req.state in ('new', 'in_progress'))
            )

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = 'north'
        else:
            had_values = bool(self.garden_area or self.garden_orientation)
            self.garden_area = 0
            self.garden_orientation = False
            if had_values:
                return {
                    'warning': {
                        'title': self.env._(
                            'Warning'
                        ),
                        'message': self.env._(
                            'Garden Area and orientation cleared'
                        )
                    }
                }

    @api.constrains("expected_price", "selling_price")
    def _check_selling_price_ratio(self):
        for prop in self:
            if float_is_zero(prop.selling_price, precision_digits=2):
                continue
            if (
                float_compare(
                    prop.selling_price,
                    prop.expected_price * 0.9,
                    precision_digits=2
                ) < 0
            ):
                raise ValidationError(
                    self.env._(
                        "Selling price cannot be lower than %(percent)s%% of the expected price.",
                        percent=90
                    )
                )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._subscribe_salesperson()
        return records

    def write(self, vals):
        res = super().write(vals)
        if "salesperson_id" in vals:
            self._subscribe_salesperson()
        return res

    def action_archive(self):
        for record in self:
            if record.state == 'sold':
                raise UserError(
                    self.env._("Sold properties cannot be archived.")
                )
        return super().action_archive()

    def action_sold(self):
        self.ensure_one()
        if self.state == "cancelled":
            raise UserError(
                self.env._("Property is cancelled already. It cannot be sold.")
            )
        if self.state == "sold":
            raise UserError(
                self.env._("This property is already sold.")
            )
        # Check if property has no accepted offer
        if "accepted" not in self.offer_ids.mapped("status"):
            raise UserError(self.env._("Accept an offer before selling"))

        self.state = "sold"
        buyers = self.offer_ids.partner_id | self.buyer_id
        self.with_context(mail_notify_author=True).message_post(
            body=Markup("<strong>%s</strong>") % self.env._("Property sold"),
            subtype_xmlid="mail.mt_comment",
            partner_ids=buyers.ids
        )
        return {
            "effect": {
                "type": "rainbow_man",
                "message": self.env._("Congratulations, The Property is Sold!")
            }
        }

    def action_cancelled(self):
        self.ensure_one()
        if self.state == "sold":
            raise UserError(
                self.env._("Property is sold already. It cannot be cancelled.")
            )
        if self.state == "cancelled":
            raise UserError(
                self.env._("This property is already cancelled")
            )
        self.state = "cancelled"
        self.message_post(
            body=self.env._("Property Cancelled")
        )

    @api.ondelete(at_uninstall=False)
    def _unlink_except_offer_received_accepted_or_sold(self):
        for record in self:
            if record.state not in ('new', 'cancelled'):
                raise UserError(
                    self.env._(
                        "Only new or cancelled properties can be deleted."
                    )
                )

    @api.autovacuum
    def _gc_state_cancelled(self):
        """Auto delete cancelled properties after 30 days of inactivity"""

        limit = fields.Datetime.subtract(fields.Datetime.now(), days=30)
        records = self.search([
            ('state', '=', 'cancelled'),
            ('write_date', '<', limit)
        ])
        if not records:
            return
        ids = records.ids
        records.unlink()
        _logger.info(
            "Autovacuum deleted %d cancelled properties %s (user: %s)",
            len(ids), ids, self.env.user.login
        )

    def _subscribe_salesperson(self):
        for record in self.filtered("salesperson_id"):
            record.message_subscribe(
                partner_ids=record.salesperson_id.partner_id.ids
            )
