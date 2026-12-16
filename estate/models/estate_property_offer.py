from odoo import fields, models

class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Many2one relation with Estate Property Model'

    price = fields.Float()
    status = fields.Selection(
        string='Offer Status',
        selection=[
            ('accepted', 'Accepted'),
            ('refused', 'Refused'),],
        help='The state of the offer',
        copy=False)

    partner_id = fields.Many2one('res.partner', required=True)
    
    # Needed because of the One2many relation in estate.property
    property_id = fields.Many2one('estate.property', required=True)