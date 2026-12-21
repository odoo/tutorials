from odoo import api, fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"
    _order = "sequence, name"

    name = fields.Char(required=True)
    property_ids = fields.One2many("estate.property", "property_type_id", string="Properties")
    sequence = fields.Integer(string="Sequence", default=1)
    offer_ids = fields.One2many("estate.property.offer", "property_type_id")
    offer_count = fields.Integer(compute="_compute_offer_count")

    _check_unique_name = models.Constraint("UNIQUE(name)", "A property type name must be unique.")

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)

    # def action_estate_property_type_offer(self):
    #     view = 'estate_offer_view_form'
    #     action = self.env['ir.actions.act_window']._for_xml_id(view)
    #     action['view_mode'] = 'list,form'
    #     return action
