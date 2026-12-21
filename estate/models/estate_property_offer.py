from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Property offers"
    _order = "price desc"

    price = fields.Float("Price", required=True)
    status = fields.Selection(
        string="Offer status",
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one(
        string="Partner",
        comodel_name="res.partner",
        required=True,
    )

    property_id = fields.Many2one(
        string="Property",
        comodel_name="estate.property",
        required=True,
    )

    validity = fields.Integer(
        string="Validity (days)",
        inverse="_inverse_validity",
        compute="_compute_validity",
    )

    date_deadline = fields.Date(
        string="Deadline",
    )

    created_date = fields.Date(
        string="Created date",
        readonly=True,
        default=lambda self: fields.Date.today(),
    )

    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True,
    )

    _price_check = models.Constraint(
        "CHECK(price > 0)",
        "Offer price should be positive!",
    )


    @api.depends("created_date", "date_deadline")
    def _compute_validity(self):
        for record in self:
            if record.date_deadline:
                diff = record.date_deadline - (
                    record.created_date or fields.Date.today()
                )
                record.validity = int(diff.days)
            else:
                record.validity = 0

    def _inverse_validity(self):
        for record in self:
            if record.created_date:
                record.date_deadline = record.created_date + relativedelta(
                    days=+record.validity,
                )
            else:
                record.date_deadline = fields.Date.today() + relativedelta(
                    days=+record.validity,
                )



    @api.model_create_multi
    def create(self, vals_list):

        for row in vals_list:
            prop = self.env["estate.property"].browse(row["property_id"])
            prop.status = "offer_received"

            for offer in prop.offer_ids:
                if row["price"] < offer["price"]:
                    raise UserError(
                        f"Offer price cannot be less than: {offer['price']}",
                    )

        return super().create(vals_list)

    def action_accept(self):
        self.ensure_one()
        for record in self:
            # self.env['estate.property.offer'].search([
            #     ['property_id', '=', record.property_id],
            #     ['status', '=', 'accepted'],
            # ])
            offers_status = record.property_id.offer_ids.mapped("status")
            any_accepted = any(
                offer_status == "accepted" for offer_status in offers_status
            )
            if any_accepted:
                raise UserError("You already have accepted an offer for this property!")

            record.status = "accepted"
            record.property_id.write(
                {
                    "status": "offer_accepted",
                    "selling_price": record.price,
                    "buyer_id": record.partner_id.id,
                },
            )
            return {
                "effect": {
                    "fadeout": "slow",
                    "message": "The property offer got accepted !",
                    "img_url": "/web/static/src/img/smile.svg",
                    "type": "rainbow_man",
                },
            }

        # if "accepted" in record.property_id.offer_ids
        return True

    def action_refuse(self):
        self.ensure_one()
        for record in self:
            record.status = "refused"
        return True
