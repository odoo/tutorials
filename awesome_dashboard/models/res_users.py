from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    awesome_dashboard_disabled_items = fields.Json(
        string="Disabled Dashboard Items",
        default=list
    )

    @property
    def SELF_READABLE_FIELDS(self):
        return super().SELF_READABLE_FIELDS + ["awesome_dashboard_disabled_items"]

    @property
    def SELF_WRITEABLE_FIELDS(self):
        return super().SELF_WRITEABLE_FIELDS + ["awesome_dashboard_disabled_items"]
