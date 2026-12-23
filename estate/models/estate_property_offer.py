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
        default=7,
    )

    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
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

    @api.depends("created_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            # if not record.date_deadline:
            #     record.validity = 7
            #     continue

            if record.created_date:
                # Convert it to datetime
                start_date = fields.Date.to_date(record.created_date)
            else:
                # default to today
                start_date = fields.Date.today()

            record.date_deadline = start_date + relativedelta(days=+record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            if record.created_date:
                start_date = fields.Date.to_date(record.created_date)
            else:
                start_date = fields.Date.today()

            record.validity = (record.date_deadline - start_date).days

            # if record.created_date:
            #     record.date_deadline = record.created_date + relativedelta(
            #         days=+record.validity,
            #     )
            # else:
            #     record.date_deadline = fields.Date.today() + relativedelta(
            #         days=+record.validity,
            #     )

    @api.model_create_multi
    def create(self, vals_list):

        for row in vals_list:
            prop = self.env["estate.property"].browse(row["property_id"])
            if prop.status == "sold":
                raise UserError("Property status is sold ! You cannot add an offer!")
            prop.status = "offer_received"

            for offer in prop.offer_ids:
                if row["price"] < offer["price"]:
                    raise UserError(
                        f"Offer price cannot be less than: {offer['price']}",
                    )

        return super().create(vals_list)

    def action_accept(self):
        self.ensure_one()
        # for record in self:
        # self.env['estate.property.offer'].search([
        #     ['property_id', '=', self.property_id],
        #     ['status', '=', 'accepted'],
        # ])
        offers_status = self.property_id.offer_ids.mapped("status")
        any_accepted = any(offer_status == "accepted" for offer_status in offers_status)
        if any_accepted:
            raise UserError("You already have accepted an offer for this property!")

        self.status = "accepted"
        self.property_id.write(
            {
                "status": "offer_accepted",
                "selling_price": self.price,
                "buyer_id": self.partner_id.id,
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

    def action_refuse(self):
        self.ensure_one()
        self.status = "refused"
