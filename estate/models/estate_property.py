import datetime

from odoo import _, api, fields, models
from odoo.exceptions import UserError

class EstateProperty(models.Model):
	_name = 'estate.property'
	_description = 'Estate Property Base Model'

	name = fields.Char(required=True)
	description = fields.Text()
	postcode = fields.Char()

	# Compute date with more months
	months_to_add = 3
	date = datetime.date.today()

	total_months = date.month - 1 + months_to_add
	new_month = total_months % 12 + 1
	year = date.year + (total_months // 12) 

	date_availability = fields.Date(
		default=datetime.date(
			year,
			new_month,
			date.day), 
		copy=False, 
		string='Available From')
	
	expected_price = fields.Char(required=True, string='Expected Price')
	selling_price = fields.Float(readonly=True, copy=False, string='Selling Price')
	bedrooms = fields.Integer(default=2, string='Number of Bedrooms')
	living_area = fields.Integer(string='Living area (sqm)')
	facades = fields.Integer()
	garage = fields.Boolean()
	garden = fields.Boolean()
	garden_area = fields.Integer(string='Garden area (sqm)')
	garden_orientation = fields.Selection(
		string='Orientation',
		selection=[
			('north', 'North'), 
			('south', 'South'), 
			('east', 'East'), 
			('west', 'West')],
		help='Orientation of the garden')
	
	active = fields.Boolean(default=True, string='Is Active')
	state = fields.Selection(
		required=True,
		string='Status',
		selection=[
			('new', 'New'), 
			('offer received', 'Offer Received'), 
			('offer accepted', 'Offer Accepted'), 
			('sold', 'Sold'),
			('cancelled', 'Cancelled'),],
		help='The state of the offer',
		readonly=True,
		default='new')

# CHAPTER 7 --------------------------------------------------------------------
	
	# Many2one
	property_type_id = fields.Many2one('estate.property.type', string='Property Type') 
	# property_type_name = fields.Char(related='property_type_id.name', readonly=False, string='Property Type')
	salesperson_id = fields.Many2one(
		'res.users',
		string='Salesperson',
		default=lambda self: self.env.user)
	buyer_id = fields.Many2one('res.partner', string='Buyer')

	# Many2many
	property_tag_ids = fields.Many2many('estate.property.tag')

	# One2many
	# Because a One2many is a virtual relationship, there must be a Many2one field defined in the comodel.
	offer_ids = fields.One2many('estate.property.offer', 'property_id')

# CHAPTER 8 --------------------------------------------------------------------
	
	total_area = fields.Integer(compute='_compute_total_area', string='Total Area (sqm)')

	@api.depends('living_area', 'garden_area')
	def _compute_total_area(self):
		for record in self:
			record.total_area = record.living_area + record.garden_area

	best_price = fields.Float(compute='_compute_best_price')

	@api.depends('offer_ids')
	def _compute_best_price(self):
		for record in self:
			record.best_price = max(record.offer_ids.mapped('price')) if record.offer_ids else 0

	@api.onchange('garden')
	def _onchange_garden(self):
		if self.garden:
			self.garden_area = 10
			self.garden_orientation = 'north'
		else:
			self.garden_area = 0
			self.garden_orientation = False
			#return {'warning': {
            #    'title': _("Warning"),
            #    'message': ('This option is not supported for Authorize.net')}}

# CHAPTER 9 --------------------------------------------------------------------

	def action_set_sold_state(self):
		for record in self:
			if record.state == 'cancel':
				raise UserError(_('Cannot sell a cancelled property!'))
			record.state = 'sold'
		return True

	def action_set_cancel_state(self):
		for record in self:
			if record.state == 'sold':
				raise UserError(_('Cannot cancel a sold property!'))
			record.state = 'cancelled'
		return True