from dateutil.relativedelta import relativedelta
from odoo import api, fields, models


class VeterinaryAnimal(models.Model):
    _name = "veterinary.animal"
    _description = "Veterinary Animal"
    _order = "name"

    name = fields.Char(required=True)
    image = fields.Image()
    birth_date = fields.Date(string="Birth Date")
    color = fields.Integer()
    gender = fields.Selection(
        string="Gender", selection=[("female", "Female"), ("male", "Male")]
    )
    weight = fields.Float(default=0)
    breed = fields.Char()
    microship_number = fields.Char()

    # region constraints
    _check_unique_name = models.Constraint(
        "UNIQUE(microship_number)", "The microship number must be unique."
    )
    # endregion

    # region computed fields
    age = fields.Integer(compute="_compute_age", string="Age (year)")
    has_owner = fields.Boolean(
        compute="_compute_has_owner",
        inverse="_inverse_has_owner",
        string="Has Owner",
        store=True,
    )
    # endregion

    # region relationships
    species_id = fields.Many2one(
        "veterinary.species", string="Species", copy=False, required=True
    )
    owner_id = fields.Many2one("res.partner", string="Owner", copy=False)
    tag_ids = fields.Many2many("veterinary.tag", string="Tags")
    consultation_ids = fields.One2many(
        comodel_name="veterinary.consultation",
        inverse_name="animal_id",
        string="Consultations",
    )
    # endregion

    # region private methods
    @api.depends("birth_date")
    def _compute_age(self):
        today = fields.Date.today()
        for record in self:
            if record.birth_date:
                record.age = relativedelta(today, record.birth_date).years
            else:
                record.age = 0

    @api.depends("owner_id")
    def _compute_has_owner(self):
        for record in self:
            record.has_owner = bool(record.owner_id)

    def _inverse_has_owner(self):
        for record in self:
            if not record.has_owner:
                record.owner_id = False

    # endregion

    @api.onchange("has_owner")
    def _onchange_has_owner(self):
        if not self.has_owner:
            self.owner_id = False
