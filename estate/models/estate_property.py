from odoo import fields, models

class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"

    name = fields.Char(required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date()
    expected_price = fields.Float(required=True)
    selling_price = fields.Float()
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(
        selection=[
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ],
    )

    property_type_id = fields.Many2one(
        "estate.property.type", string="Property Type"
    )

    buyer_id = fields.Many2one("res.partner", string="Buyer", copy=False)

    salesperson_id = fields.Many2one(
        "res.users", string="Salesperson", default=lambda self: self.env.user
    )

    tag_ids = fields.Many2many(
        "estate.property.tag", string="Tags"
    )

    offer_ids = fields.One2many(
        "estate.property.offer", "property_id", string="Offers"
    )
