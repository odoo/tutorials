from odoo import models, fields, api


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type Model"
    _order = 'name'

    name = fields.Char(required=True)
    property_ids = fields.One2many(
        comodel_name='estate.property', inverse_name='property_type_id', string='Properties')
    sequence = fields.Integer(default=1)
    offer_ids = fields.One2many(
        comodel_name='estate.property.offer', inverse_name='property_type_id', store=True)
    offer_count = fields.Integer(compute="_compute_offers_count")

    _check_name = models.Constraint(
        'UNIQUE(name)',
        'The Property Type name must be Unique!'
    )

    @api.depends('offer_ids')
    def _compute_offers_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)

    def action_offers_with_property_type(self):
        self.ensure_one()

        offer_list_view_action = self.env["ir.actions.actions"]._for_xml_id(
            "estate.estate_property_offer_model_action")
        offer_list_view_action['context'] = {
            **self.env.context,
            'is_property_invisible': False
        }
        return offer_list_view_action
