from odoo import fields, models

ORIENTATION = [
    ("north", "North"),
    ("south", "South"),
    ("east", "East"),
    ("west", "West"),
]


class EstateProperty(models.Model):
    _name = "estate_property"
    _description = "An estate property"

    name = fields.Char("Estate Name", required=True)
    description = fields.Text()
    postcode = fields.Char("Post Code")
    date_availability = fields.Date()
    expected_price = fields.Float(required=True)
    selling_price = fields.Float()
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(ORIENTATION)
