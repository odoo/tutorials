from odoo import api, fields, models
from odoo.exceptions import UserError


class VeterinaryConsultation(models.Model):
    _name = "veterinary.consultation"
    _description = "Veterinary Consultation"
    _order = "date desc"

    date = fields.Datetime(required=True, default=fields.Datetime.now)
    reason = fields.Char(required=True)
    diagnosis = fields.Text()
    next_reminder_date = fields.Date()
    fee = fields.Float(default=0.0)
    state = fields.Selection(
        string="State",
        selection=[
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        required=True,
        copy=False,
    )

    # region constraints
    _check_fee_greater_than_zero = models.Constraint(
        "CHECK(fee >= 0)", "The fee must be positive."
    )
    # endregion

    # region computed fields

    # endregion

    # region relationships
    animal_id = fields.Many2one("veterinary.animal", required=True)
    owner_id = fields.Many2one(related="animal_id.owner_id", string="Owner", store=True)
    vet_id = fields.Many2one(
        "res.users", string="Veterinary", default=lambda self: self.env.user
    )
    # endregion

    # region private methods
    @api.ondelete(at_uninstall=False)
    def _unlink_except_draft_or_cancelled(self):
        if any(record.state not in ("draft", "cancelled") for record in self):
            raise UserError(
                self.env._("Can only delete a draft or a cancelled consultation.")
            )

    # endregion

    def action_confirm(self):
        if any(record.state == "cancelled" for record in self):
            raise UserError(
                self.env._("A cancelled consultation cannot me marked as confirmed.")
            )
        self.state = "confirmed"
        return True

    def action_done(self):
        if any(record.state == "cancelled" for record in self):
            raise UserError(
                self.env._("A cancelled consultation cannot be marked as done.")
            )
        self.state = "done"
        return True

    def action_cancel(self):
        if any(record.state == "done" for record in self):
            raise UserError(self.env._("A completed consultation cannot be cancelled."))
        self.state = "cancelled"
        return True
