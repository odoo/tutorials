from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Real Estate Property"
    _order = "id desc"

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date(
        copy=False,
        default=lambda self: fields.Date.add(fields.Date.today(), months=3),
    )

    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(
        [
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ]
    )
    active = fields.Boolean(default=True)
    state = fields.Selection(
        [
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        default="new",
        store=True,
        tracking=True,
    )

    property_type_id = fields.Many2one("estate.property.type")
    buyer_id = fields.Many2one("res.partner", copy=False)
    salesperson_id = fields.Many2one("res.users", default=lambda self: self.env.user)
    tag_ids = fields.Many2many("estate.property.tag")
    offer_ids = fields.One2many("estate.property.offer", "property_id")
    total_area = fields.Integer(compute="_compute_total_area")
    best_price = fields.Float(compute="_compute_best_price")

    event_id = fields.Integer()

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        # breakpoint()
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):

        for record in self:
            record.best_price = max(record.offer_ids.mapped("price"), default=0)

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = 0
            self.garden_orientation = ""

    def action_on_sold_button(self):
        self.ensure_one()

        if not self.buyer_id:
            raise UserError(
                self.env._(
                    "Please assign a buyer_id before sending the Sold confirmation email."
                )
            )

        template = self.env.ref(
            "estate.email_template_estate_sold", raise_if_not_found=False
        )

        return {
            "type": "ir.actions.act_window",
            "view_mode": "form",
            "res_model": "mail.compose.message",
            "views": [(False, "form")],
            "view_id": False,
            "target": "new",
            "context": {
                "default_model": "estate.property",
                "default_email_to": self.buyer_id.email,
                "default_partner_ids": [self.buyer_id.id],
                "default_res_ids": self.ids,
                "default_template_id": template.id if template else False,
                "default_composition_mode": "comment",
                "mark_estate_as_sold": True,
            },
        }

    def message_post(self, **kwargs):
        res = super().message_post(**kwargs)
        if (
            self.env.context.get("mark_estate_as_sold")
            and self.state == "offer_accepted"
        ):
            self.state = "sold"
            # self.create_invoice()
        return res

    # def create_invoice(self):
    #     return True

    def action_on_cancel_button(self):
        if self.state != "sold":
            self.state = "cancelled"
        else:
            raise UserError(self.env._("Sold property cannot be cancelled."))

    _check_expected_price = models.Constraint(
        "CHECK(expected_price > 0)",
        "The expected price of property must be positive",
    )
    _check_selling_price = models.Constraint(
        "CHECK(selling_price >= 0)",
        "The selling price of property must be positive",
    )

    @api.constrains("selling_price", "expected_price")
    def _check_selling_price(self):
        for record in self:
            if float_is_zero(record.selling_price, precision_rounding=0.01):
                continue

            min_price = record.expected_price * 0.9

            if (
                float_compare(record.selling_price, min_price, precision_rounding=0.01)
                < 0
            ):
                raise ValidationError(
                    self.env._(
                        "Selling price cannot be less than 90% of expected price."
                    )
                )

    @api.ondelete(at_uninstall=False)
    def _unlink_if_property_not_new_and_cancelled(self):
        for record in self:
            if record.state not in ("new", "cancelled"):
                raise UserError(self.env._("Property can't be deleted"))

    @api.model_create_multi
    def create(self, vals_list):
        record = super().create(vals_list)
        # if vals_list:
        #     data = self.env["event.event"].create(
        #         {"name": "open house " + vals_list[0].get("name")}
        #     )
        #     record.event_id = data.id

        return record

    def action_open_event(self):
        # self.ensure_one()
        # return {
        #     "type": "ir.actions.act_window",
        #     "name": "Open House Event",
        #     "res_model": "event.event",
        #     "view_mode": "form",
        #     "res_id": self.event_id,
        #     "target": "current",
        # }
        return {}
