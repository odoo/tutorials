from datetime import date, datetime, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.translate import _


class PropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "An offer for a Estate Property"

    # Fields
    price = fields.Float(string="Price")
    status = fields.Selection(
        string="Status",
        selection=[("accepted", "Accepted"), ("refused", "Refused")],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True)
    validity = fields.Integer(
        string="Validity (days)",
        default=7,
    )
    deadline = fields.Date(
        string="Deadline",
        compute="_compute_deadline",
        inverse="_inverse_deadline",
    )

    # Constraints
    _price_strict_pos = models.Constraint(
        "CHECK(price >= 0)",
        "An offer price must be strictly positive",
    )

    # Computed fields
    @api.depends("validity")
    def _compute_deadline(self):
        for record in self:
            create_date = record.create_date
            if not create_date:
                create_date = date.today()
            record.deadline = create_date - timedelta(record.validity)

    # Public Functions
    def _inverse_deadline(self):
        self.ensure_one()
        create_date = self.create_date
        if not create_date:
            create_date = date.today()

            deadline_datetime = datetime(
                self.deadline.year,
                self.deadline.month,
                self.deadline.day,
            )
            self.validity = (create_date - deadline_datetime) / timedelta(days=1)

    def accept_offer_action(self):
        self.ensure_one()
        if self.status:
            raise UserError(_("Offer already accepted/rejected"))
        for offer_id in self.property_id.offer_ids:
            if offer_id.status == "accepted":
                raise UserError(_("An offer is already accepted"))
        self.property_id.selling_price = self.price
        self.property_id.buyer_id = self.partner_id
        self.status = "accepted"

    def refuse_offer_action(self):
        self.ensure_one()
        if self.status:
            raise UserError(_("Offer already accepted/rejected"))
        self.status = "refused"
