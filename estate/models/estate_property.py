from odoo import fields, models

class EstateProperty(models.Model):
	_name = 'estate_property'
	_description = 'This is Estate'

	name = fields.Char(required=True)
	description = fields.Text()
	postcode = fields.Char()
	date_availability = fields.Date()
	expected_price = fields.Char(required=True)
	selling_price = fields.Float()
	bedrooms = fields.Integer()
	living_area = fields.Integer()
	facades = fields.Integer()
	garage = fields.Boolean()
	garden_area = fields.Integer()
	garden_orientation = fields.Selection(
		string='Orientation',
		selection=[
			('north', 'North'), 
			('south', 'South'), 
			('east', 'East'), 
			('west', 'West')],
		help="Which way is the garden oriented on?")
