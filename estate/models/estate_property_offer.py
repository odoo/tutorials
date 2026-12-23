from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError

# Selection lists

STATUSES = [
    ("pending", "Pending"),
    ("refused", "Refused"),
    ("accepted", "Accepted"),
]


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "An offer made on a property"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(STATUSES, copy=False, default="pending")
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_deadline",
        inverse="_inverse_deadline",
    )
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True,
    )

    _check_price = models.Constraint(
        "CHECK(price >=0)",
        "The price cannot be below 0 !",
    )

    @api.depends("validity", "create_date")
    def _compute_deadline(self):
        for record in self:
            if record.create_date:
                record.date_deadline = record.create_date.date() + relativedelta(
                    days=record.validity,
                )
            else:
                record.date_deadline = fields.Date.today() + relativedelta(
                    days=record.validity,
                )

    def _inverse_deadline(self):
        for record in self:
            if record.create_date:
                delta = record.date_deadline - record.create_date.date()
                record.validity = max(delta.days, 0)
            else:
                record.validity = 0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            estate_property = self.env["estate.property"].browse(vals["property_id"])
            if estate_property.state == "new":
                estate_property.state = "received"
            if estate_property.state == "sold":
                raise UserError(
                    self.env._(
                        "This property has already been sold. No more offers can be created.",
                    ),
                )
        return super().create(vals_list)

    def accept_offer(self):
        for record in self:
            if record.property_id.get_accepted_offer():
                raise UserError(
                    record.env._("A property can only have one accepted offer !"),
                )
            if record.property_id.state in ("accepted", "sold", "cancelled"):
                raise UserError(
                    record.env._(
                        "This property cannot accept any offer due to its state !",
                    ),
                )
            record.property_id.state = "accepted"
            record.status = "accepted"

    def reject_offer(self):
        for record in self:
            if record.property_id.state == "sold":
                raise UserError(record.env._("This property has already been sold !"))
            record.status = "refused"
