from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyMaintenance(models.Model):
    _name = 'estate.property.maintenance'
    _description = 'Real Estate Property Maintenance'

    def _get_default_deadline(self):
        return fields.Date.add(fields.Date.context_today(self), days=7)

    name = fields.Char(required=True, string="Issue Summary")
    property_id = fields.Many2one(
        comodel_name="estate.property",
        ondelete="cascade",
        required=True
    )
    maintenance_type = fields.Selection(
        selection=[
            ('cleaning', "Cleaning"),
            ('electrical', "Electrical"),
            ('plumbing', "Plumbing"),
            ('structural', "Structural"),
            ('other', "Other")
        ],
        default="plumbing"
    )
    currency_id = fields.Many2one(
        related="property_id.currency_id"
    )
    estimated_cost = fields.Monetary()
    actual_cost = fields.Monetary(
        copy=False
    )
    deadline = fields.Date(
        copy=False,
        default=_get_default_deadline,
        required=True
    )
    state = fields.Selection(
        selection=[
            ('new', "New"),
            ('in_progress', "In Progress"),
            ('done', "Completed"),
            ('cancelled', "Cancelled"),
        ],
        default="new",
        copy=False
    )
    technician_id = fields.Many2one(
        comodel_name="res.partner",
        copy=False
    )

    _check_estimated_cost = models.Constraint(
        "CHECK(estimated_cost > 0)",
        "Estimated cost must be strictly positive."
    )

    @api.constrains("deadline")
    def _check_deadline(self):
        if self.deadline < fields.Date.context_today(self):
            raise ValidationError("Deadline cannot be past date.")

    @api.constrains("state")
    def _check_actual_cost(self):
        if self.state == 'done' and self.actual_cost <= 0:
            raise ValidationError("Actual cost must be strictly positive.")

    def action_start_work(self):
        if self.state == 'done':
            raise ValidationError("Request marked completed. State cannot be changed.")
        elif self.state == 'cancelled':
            raise ValidationError("Request marked cancelled. State cannot be changed.")
        self.state = 'in_progress'

    def action_done(self):
        if self.state != 'cancelled':
            self.state = 'done'
        else:
            raise ValidationError("Request marked cancelled. State cannot be changed.")

    def action_cancel(self):
        if self.state != 'done':
            self.state = 'cancelled'
        else:
            raise ValidationError("Request marked completed. State cannot be changed.")
