from dateutil import relativedelta

from odoo import api, exceptions, fields, models


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _order = "price desc"
    _description = "Property Offer"

    price = fields.Float()
    status = fields.Selection(
        copy=False, selection=[("acc", "Accepted"), ("ref", "Refused")]
    )
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    validity = fields.Integer(
        default=7, compute="_inverse_deadline", inverse="_compute_deadline", store=True
    )
    date_deadline = fields.Date(
        compute="_compute_deadline", inverse="_inverse_deadline"
    )
    property_type_id = fields.Many2one(
        "estate.property.type",
        string="Property Type",
        related="property_id.property_type_id",
        store=True,
    )

    _price_check = models.Constraint(
        "CHECK(price > 0)", "The Price should be strictely positive."
    )

    @api.depends("validity", "create_date")
    def _compute_deadline(self):
        for rec in self:
            if rec.create_date:
                rec.date_deadline = fields.Date.to_date(
                    rec.create_date
                ) + relativedelta.relativedelta(days=rec.validity)
            else:
                rec.date_deadline = fields.Date.today() + relativedelta.relativedelta(
                    days=rec.validity
                )

    @api.depends("create_date", "date_deadline")
    def _inverse_deadline(self):
        for rec in self:
            if rec.create_date:
                rec.validity = (
                    rec.date_deadline - fields.Date.to_date(rec.create_date)
                ).days
            else:
                if rec.date_deadline:
                    rec.validity = (rec.date_deadline - fields.Date.today()).days

    def action_accept_offer(self):
        for rec in self:
            if rec.property_id.state == "accepted":
                raise exceptions.UserError(
                    self.env._("Another offer has already been accepted before.")
                )
            if rec.status:
                raise exceptions.UserError(
                    self.env._("You can't accept an offer already accepted or refused.")
                )

            rec.status = "acc"
            rec.property_id.selling_price = rec.price
            rec.property_id.state = "accepted"
            rec.property_id.buyer_id = rec.partner_id
            for other in rec.property_id.offer_ids:
                if other != rec:
                    other.status = "ref"

    def action_refuse_offer(self):
        for rec in self:
            if rec.status:
                raise exceptions.UserError(
                    self.env._("You can't refuse an offer already accepted or refused.")
                )
            rec.status = "ref"

    @api.model_create_multi
    def create(self, vals_list):
        for val in vals_list:
            prop = self.env["estate.property"].browse(val["property_id"])
            if prop.state == "sold":
                raise exceptions.UserError(
                    self.env._("You can't create an offer for a sold property")
                )

            if val.get("price", 0) < prop.best_price:
                raise exceptions.UserError(
                    self.env._(
                        "You can't create an offer with a lower best price than already existing"
                    )
                )
            if prop.state == "new":
                prop.state = "offer"
        return super().create(vals_list)
