from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase


class TestEstateFlow(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.property = cls.env['estate.property'].create({'name': 'Test Property', 'expected_price': 1000.00, 'state': 'offer_received', 'garden_area': 20, 'garden_orientation': 'south'})
        cls.partner = cls.env["res.partner"].create({"name": "partner", "company_id": False})

        cls.offer = cls.env['estate.property.offer'].create({'price': 900.00, 'property_id': cls.property.id, 'partner_id': cls.partner.id})

        cls.property.property_offer_ids = cls.offer

    def test_action_set_sold(self):
        """Test that the sell action throws error when selling without accepted offer."""
        with self.assertRaises(UserError):
            self.property.action_set_sold()

    def test_action_accept_offer(self):
        """Test that the accept offer action throws error if property is sold."""
        self.property.state = 'sold'
        with self.assertRaises(UserError):
            self.offer.action_accept_offer()

    def test_form_garden_area_orientation_onchange(self):
        """Test that the garden_area and garden_oritentation fields change when garden checkbox is turned on."""
        with Form(self.property) as form:
            self.assertEqual(form.garden_area, 20)
            self.assertEqual(form.garden_orientation, 'south')

            form.garden = True

            self.assertEqual(form.garden_area, 10)
            self.assertEqual(form.garden_orientation, 'north')
