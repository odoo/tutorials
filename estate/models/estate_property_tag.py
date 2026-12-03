from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import escape_psql


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag"
    _order = "name desc"

    name = fields.Char(required=True)
    color = fields.Integer()

    @api.constrains("name")
    def _check_unique_tag_name(self):
        seen_names = set()
        for record in self:
            if not record.name:
                continue
            stripped_name = record.name.strip()
            normalized = stripped_name.lower()
            if normalized in seen_names:
                raise ValidationError(
                    self.env._("A tag with this name already exists.")
                )
            seen_names.add(normalized)

            tag_present = record.search_count(
                [
                    ("id", "!=", record.id),
                    ("name", "=ilike", escape_psql(stripped_name)),
                ]
            )
            if tag_present:
                raise ValidationError(
                    self.env._("A tag with this name already exists.")
                )
