from odoo import fields, models
from odoo.exceptions import UserError


class AssignProperty(models.TransientModel):
    _name = "assign.property"
    _description = "Assign Property Type Wizard"

    property_type_id = fields.Many2one(
        "estate.property.type",
        default=lambda self: self._get_default_type(),
    )
    name = fields.Char(related="property_type_id.name")
    property_ids = fields.Many2many("estate.property")

    def _get_default_type(self):
        active_ids = self.env.context.get("active_ids", [])
        if len(active_ids) > 1:
            raise UserError(self.env._("Select only one"))
        return active_ids[0] if active_ids else False

    def action_on_assign_property_type(self):
        for rec in self.property_ids:
            rec.property_type_id = self.property_type_id
