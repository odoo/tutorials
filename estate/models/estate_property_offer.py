from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Real Estate Property Offer'
    _rec_name = 'property_id'

    price = fields.Float()
    status = fields.Selection(
        copy=False,
        selection=[
            ('accepted', "Accepted"),
            ('refused', "Refused")
        ]
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        required=True
    )
    property_id = fields.Many2one(
        comodel_name="estate.property",
        required=True
    )
    validity = fields.Integer(
        default=7,
        string="Validity (days)"
    )
    date_deadline = fields.Date(
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
        string="Deadline"
    )

    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for offer in self:
            start = (offer.create_date or fields.Datetime.now()).date()
            offer.date_deadline = fields.Date.add(
                start,
                days=offer.validity
            )

    def _inverse_date_deadline(self):
        for offer in self:
            start = (offer.create_date or fields.Datetime.now()).date()
            offer.validity = (offer.date_deadline - start).days

    def action_accepted(self):
        self.ensure_one()
        (self.property_id.offer_ids - self).write({"status": "refused"})
        self.property_id.write({
            "buyer_id": self.partner_id.id,
            "selling_price": self.price
        })
        self.status = "accepted"
        return True

    def action_refused(self):
        self.ensure_one()
        if self.status == "accepted":
            self.property_id.write({
                "selling_price": 0,
                "buyer_id": False
            })
            self.status = "refused"
        return True

    @api.ondelete(at_uninstall=False)
    def _unlink_except_accepted(self):
        for offer in self:
            if offer.status == "accepted":
                raise UserError(
                    self.env._("Accepted offer cannot be deleted.")
                )
