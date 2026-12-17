from dateutil.relativedelta import relativedelta

from odoo import fields, models

ORIENTATION = [
    ("north", "North"),
    ("south", "South"),
    ("east", "East"),
    ("west", "West"),
]

STATE = [
    ("new", "New"),
    ("received", "Offer Received"),
    ("accepted", "Offer Accepted"),
    ("sold", "Sold"),
    ("cancelled", "Cancelled"),
]

availability = fields.Date().today() + relativedelta(months=3)


class EstateProperty(models.Model):
    _name = "estate_property"
    _description = "An estate property"

    name = fields.Char("Estate Name", required=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date("Available From", copy=False, default=availability)
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer("Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(ORIENTATION, default=ORIENTATION[0][0])

    property_type_id = fields.Many2one("estate_property_type", string="Property Type")
    salesperson_id = fields.Many2one("res.users", default=lambda self: self.env.uid)
    buyer_id = fields.Many2one("res.partner", copy=False)

    tag_ids = fields.Many2many("estate_property_tag", string="Tags")
    offer_ids = fields.One2many("estate_property_offer", "property_id")

    active = fields.Boolean("Active", default=True)
    state = fields.Selection(STATE, required=True, copy=False, default=STATE[0][0])
