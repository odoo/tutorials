from odoo import api, fields, models


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"

    price = fields.Float()
    status = fields.Selection(
        copy=False, selection=[('accepted', "Accepted"), ('refused', "Refused")]
    )
    partner_id = fields.Many2one(comodel_name="res.partner", required=True)
    property_id = fields.Many2one(
        comodel_name="estate.property", required=True)
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_date_deadline", inverse="_inverse_date_deadline")

    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for d in self:
            if d.create_date:
                d.date_deadline = fields.Date.add(
                    d.create_date, days=d.validity)
            else:
                d.date_deadline = fields.Date.add(
                    fields.Date.today(), days=d.validity)

    def _inverse_date_deadline(self):
        for i in self:
            if i.create_date:
                i.validity = (i.date_deadline - i.create_date.date()).days
            else:
                i.validity = (i.date_deadline - fields.Date.today()).days
