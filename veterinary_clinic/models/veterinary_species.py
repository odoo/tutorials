from odoo import fields, models


class VeterinarySpecies(models.Model):
    _name = "veterinary.species"
    _description = "Veterinary Species"
    _order = "name"

    name = fields.Char(required=True)
    color = fields.Integer()

    # region constraints
    _check_unique_name = models.Constraint(
        "UNIQUE(name)", "The name of a species must be unique."
    )
    # endregion

    # region relationships
    animal_ids = fields.One2many(
        comodel_name="veterinary.animal", inverse_name="species_id", string="Animals"
    )
    # endregion
