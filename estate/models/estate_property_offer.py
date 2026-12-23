from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.float_utils import float_compare


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True)
    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    property_type_id = fields.Many2one(
        "estate.property.type",
        related="property_id.property_type_id",
        store=True,
    )

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "Offer price must be strictly positive",
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            if not record.validity:
                record.date_deadline = None
                continue
            create_date = fields.Date.to_date(record.create_date) or fields.Date.today()
            record.date_deadline = fields.Date.add(
                create_date,
                days=record.validity,
            )

    def _inverse_date_deadline(self):
        for record in self:
            if not record.date_deadline:
                record.validity = 0
                continue
            create_date = fields.Date.to_date(record.create_date) or fields.Date.today()
            record.validity = (record.date_deadline - create_date).days

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property = self.env["estate.property"].browse(vals["property_id"])
            if (
                float_compare(
                    vals.get("price", 0.0),
                    max(property.offer_ids.mapped("price"), default=0.0),
                    precision_rounding=0.01,
                )
                < 0
            ):
                raise UserError(
                    self.env._(
                        "Offer price can not be less than existing offer price.",
                    ),
                )
            property.state = "offer_received"
        return super().create(vals_list)

    def action_accept(self):
        for record in self:
            if record.property_id.state == "offer_accepted":
                raise UserError(
                    self.env._("This property already has an accepted offer.")
                )
            record.status = "accepted"
            record.property_id.buyer_id = record.partner_id
            record.property_id.selling_price = record.price
            record.property_id.state = "offer_accepted"

    def action_refuse(self):
        for record in self:
            record.status = "refused"
