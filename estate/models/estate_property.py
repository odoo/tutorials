import datetime

from odoo import fields, models

class EstateProperty(models.Model):
	_name = 'estate.property'
	_description = 'This is Estate'

	name = fields.Char(required=True)
	description = fields.Text()
	postcode = fields.Char()

	# Compute date with more months
	months_to_add = 3
	date = datetime.date.today()

	total_months = date.month - 1 + months_to_add
	new_month = total_months % 12 + 1
	year = date.year + (total_months // 12) 

	date_availability = fields.Date(default=datetime.date(
		year,
		new_month,
		date.day), copy=False)
	expected_price = fields.Char(required=True)
	selling_price = fields.Float(readonly=True, copy=False)
	bedrooms = fields.Integer(default=2)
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
		help="Orientation of the garden")
	active = fields.Boolean(default=True)
	state = fields.Selection(
		required=True,
		string='Status',
		selection=[
			('new', 'New'), 
			('offer received', 'Offer Received'), 
			('offer accepted', 'Offer Accepted'), 
			('sold', 'Sold'),
			('cancelled', 'Cancelled'),],
		help="The state of the offer",
		readonly=True,
		default='new',
		)