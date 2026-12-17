from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError

# Selection lists

STATUSES = [
    ("pending", "Pending"),
    ("refused", "Refused"),
    ("accepted", "Accepted"),
]

# Error messages

ACCEPTANCE_ERROR_MSG = "A property can only have one accepted offer !"
REFUSAL_ERROR_MSG = "You are trying to refuse and already accepted offer !"


class EstatePropertyOffer(models.Model):
    _name = "estate_property_offer"
    _description = "An offer made on a property"
    _check_price = models.Constraint(
        "CHECK(price >=0)",
        "The price cannot be below 0 !",
    )

    price = fields.Float()
    status = fields.Selection(STATUSES, copy=False)

    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_deadline",
        inverse="_inverse_deadline",
    )

    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate_property", required=True)

    @api.depends("validity", "create_date")
    def _compute_deadline(self):
        for record in self:
            if record.date_deadline:
                record.date_deadline = record.created_date.date() + relativedelta(
                    days=record.validity,
                )
            else:
                record.date_deadline = fields.Date.today() + relativedelta(
                    days=record.validity,
                )

    def _inverse_deadline(self):
        for record in self:
            if record.date_deadline:
                delta = record.date_deadline - fields.Date.today()
                record.validity = max(delta.days, 0)
            else:
                record.validity = 0

    def accept_offer(self):
        for record in self:
            if record.property_id.state == "sold":
                raise UserError(ACCEPTANCE_ERROR_MSG)
            record.status = "accepted"
            # Declaring the sale here invalidates the use of the Sold button a bit.
            # record.property_id.state = "sold"
            # record.property_id.selling_price = record.price
            # record.property_id.buyer_id = record.partner_id

    def reject_offer(self):
        for record in self:
            # Unsure if it's a good idea to block.
            # Maybe only a warning, asking if they're really sure
            # (need to link to an actual action in view then ?)
            # Then unselling the house and putting the offer to refused
            # if record.status == "accepted":
            #    raise UserError(REFUSAL_ERROR_MSG)
            record.status = "refused"
