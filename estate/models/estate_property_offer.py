from odoo import fields, models


class EstatePropertyoffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "id"
    price = fields.Float()
    status = fields.Selection(
            selection=[
                ("accepted", "Accepted"),
                ("refused", "Refused"),
            ],
            copy=False,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        required=True,
    )
    property_id = fields.Many2one(
        comodel_name="estate.property",
        required=True,
        string="Offers",
    )
