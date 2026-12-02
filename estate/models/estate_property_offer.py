from odoo import api, fields, models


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
