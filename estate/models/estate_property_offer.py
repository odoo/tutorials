from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Many2one relation with Estate Property Model"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(
        string="Offer Status",
        selection=[("accepted", "Accepted"), ("refused", "Refused")],
        help="The state of the offer",
        copy=False,
    )

    # Buyer
    partner_id = fields.Many2one("res.partner", required=True)

    # Needed because of the One2many relation in estate.property
    property_id = fields.Many2one("estate.property", required=True)

    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_deadline",
        inverse="_inverse_deadline",
    )

    @api.depends("validity", "create_date")
    def _compute_deadline(self):
        for record in self:
            start_date = (
                record.create_date.date() if record.create_date else fields.Date.today()
            )
            record.date_deadline = start_date + timedelta(days=record.validity)

    def _inverse_deadline(self):
        for record in self:
            start_date = (
                record.create_date.date() if record.create_date else fields.Date.today()
            )
            record.validity = (record.date_deadline - start_date).days

    def action_accept_offer(self):
        for record in self:
            for offer in record.property_id.offer_ids:
                if offer != record and offer.status == "accepted":
                    raise UserError(
                        _(
                            "Cannot accept another offer!",
                        ),
                    )

            record.status = "accepted"
            record.property_id.buyer_id = record.partner_id
            record.property_id.selling_price = record.price
            record.property_id.state = "offer accepted"
        return True

    def action_refuse_offer(self):
        for record in self:
            record.status = "refused"
        return True

    # CHAPTER 10 ---------------------------------------------------------------

    _check_price = models.Constraint(
        "CHECK(price > 0.0)",
        "The Offer Price must be higher than zero!",
    )

    # CHAPTER 11 ---------------------------------------------------------------

    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True,
    )
