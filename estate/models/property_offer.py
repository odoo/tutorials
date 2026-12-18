from datetime import date, datetime, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.translate import _


class PropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "An offer for a Estate Property"
    _order = "price desc"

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
    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True,
    )

    # Constraints
    _price_strict_pos = models.Constraint(
        "CHECK(price >= 0)",
        "An offer price must be strictly positive",
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property_id = self.env["estate.property"].browse(vals["property_id"])
            if property_id.state == "new":
                property_id.state = "offer_received"

            for record in property_id.offer_ids:
                if vals["price"] < record.price:
                    raise UserError(
                        _(
                            "Cannot create an offer with a lower price than an existing offer",
                        ),
                    )
        return super().create(vals)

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
        for record in self:
            create_date = record.create_date
            if not create_date:
                create_date = date.today()

                deadline_datetime = datetime(
                    record.deadline.year,
                    record.deadline.month,
                    record.deadline.day,
                )
                record.validity = (create_date - deadline_datetime) / timedelta(days=1)

    def accept_offer_action(self):
        self.ensure_one()
        if self.status:
            raise UserError(_("Offer already accepted/rejected"))
        for offer_id in self.property_id.offer_ids:
            if offer_id.status == "accepted":
                raise UserError(_("An offer is already accepted"))
        self.property_id.selling_price = self.price
        self.property_id.buyer_id = self.partner_id
        self.property_id.state = "offer_accepted"
        self.status = "accepted"

    def refuse_offer_action(self):
        self.ensure_one()
        if self.status:
            raise UserError(_("Offer already accepted/rejected"))
        self.status = "refused"
