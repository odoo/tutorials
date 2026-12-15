from odoo import models, fields

class EstateProperty(models.Model):
    _name = "estate_property"
    _description = "This is an estate property"

    name = fields.Char(required = True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date()
    expected_price = fields.Float(required = True)
    selling_price = fields.Float()
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(string="Garden Orientation", selection = [("n", "North"), ("s", "South"),("w", "West"),("e", "East")], help="used to separate property by the garden orientation")
