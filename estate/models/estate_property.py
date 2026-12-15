
from odoo import fields, models

class EstateProperty(models.Model):
    _name = 'estate.property'
    _description='Estate Property'

    name = fields.Char('Name', required=True)
    description = fields.Text('Description', )
    postcode = fields.Char('Postcode')
    date_availability = fields.Char('Date')
    expected_price = fields.Float('Expected price', required=True)
    selling_price = fields.Float('Selling price', required=True)
    bedrooms = fields.Integer('# Bedrooms', required=True)
    living_area_sqm = fields.Integer('Living Area (sqm)', required=True)
    facades = fields.Integer('Facades', required=True)
    garage = fields.Boolean('Has garage', help='fill in if it has garage')
    garden = fields.Boolean('Has garden', help='fill in if it has garden')
    garden_area = fields.Integer('Garden area')
    garden_orientation = fields.Selection(
        string='Garden orientation',
        selection=[('north', 'North'), ('south', 'South'), ('east', 'East'), ('west', 'West')])




    property_type  = fields.Selection(
        string= 'Property type',
        selection= [('apartment', 'Apartment'), ('house', 'House')]
    )
