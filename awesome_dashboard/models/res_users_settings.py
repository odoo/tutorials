from odoo import models, fields


class ResUsersSettings(models.Model):
    _inherit = "res.users.settings"

    removed_ids = fields.Json()
