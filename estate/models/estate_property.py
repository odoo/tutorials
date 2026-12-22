from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools import float_utils
from datetime import timedelta


class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Estate Property'
    _order = 'id desc'

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        default=lambda x: fields.Date.today() + timedelta(days=90), copy=False, string="Available From",
    )
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False, compute="_compute_selling_price", store=True)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer(string="Garden Area (sqm)")
    garden_orientation = fields.Selection(
        selection=[('north', 'North'), ('south', 'South'), ('east', 'East'), ('west', 'West')])
    active = fields.Boolean(default=True)
    state = fields.Selection(
        selection=[
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("canceled", "Canceled"),
        ],
        default="new",
    )
    property_type_id = fields.Many2one("estate.property.type", string="Property Types")
    buyer_id = fields.Many2one("res.partner", string="Buyer", copy=False, compute="_compute_buyer_id")
    salesperson_id = fields.Many2one("res.users", string="Salesperson", default=lambda self: self.env.user)
    property_tag_ids = fields.Many2many("estate.property.tag", string="Property Tags")
    offer_ids = fields.One2many("estate.property.offer", "property_id")
    total_area = fields.Integer(compute="_compute_total_area", string="Total Area (sqm)")
    best_price = fields.Float(compute="_compute_best_price", string="Best Offer")

    _check_expected_price = models.Constraint("CHECK (expected_price > 0)", "A property expected price must be strictly positive.")
    _check_selling_price = models.Constraint("CHECK (selling_price >= 0)", "A property selling price must be positive.")

    @api.depends("offer_ids.status", "offer_ids.price")
    def _compute_selling_price(self):
        for record in self:
            accepted_offers = record.offer_ids.filtered(lambda o: o.status == "accepted")
            record.selling_price = accepted_offers.mapped("price")[0] if accepted_offers else 0

    @api.depends("offer_ids.status", "offer_ids.partner_id")
    def _compute_buyer_id(self):
        for record in self:
            accepted_offers = record.offer_ids.filtered(lambda o: o.status == "accepted")
            record.buyer_id = accepted_offers.mapped("partner_id")[0] if accepted_offers else None

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            record.best_price = max(record.offer_ids.mapped("price")) if record.offer_ids else 0

    @api.constrains("expected_price")
    def _check_offer_expected_price_constraint(self):
        for record in self:
            if record.selling_price > 0 and float_utils.float_compare(record.selling_price, 0.9 * record.expected_price, precision_digits=2) < 0:
                raise UserError(self.env._("The selling price must be at least 90% of the expected price."))

    @api.onchange("garden")
    def _onchange_garden(self):
        self.garden_area = 10 if self.garden else 0
        self.garden_orientation = "north" if self.garden else None

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_canceled(self):
        if any(property.state not in ["new", "canceled"] for property in self):
            raise UserError(self.env._("Only new and canceled properties can be deleted."))

    def action_sold(self):
        for record in self:
            if record.state == "canceled":
                raise UserError(self.env._("Canceled properties cannot be sold."))
            record.state = "sold"
        return True

    def action_cancel(self):
        for record in self:
            if record.state == "sold":
                raise UserError(self.env._("Sold properties cannot be canceled."))
            record.state = "canceled"
        return True
