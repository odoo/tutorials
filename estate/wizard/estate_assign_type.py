from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyTypeAssign(models.TransientModel):
    _name = "estate.property.type.assign"
    _description = "Assign Property Type Wizard"

    property_type_id = fields.Many2one(
        "estate.property.type",
        default=lambda self: self._get_default_type(),
    )
    property_ids = fields.Many2many("estate.property")
    name = fields.Char(related="property_type_id.name")

    @api.model
    def _get_default_type(self):
        active_ids = self.env.context.get("active_ids", [])
        if len(active_ids) > 1:
            raise UserError(self.env._("Please select only one property type."))
        return active_ids[0] if active_ids else False

    def action_on_assign_property_type(self):
        self.ensure_one()
        self.property_ids.write({"property_type_id": self.property_type_id.id})
