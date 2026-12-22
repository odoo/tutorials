from odoo.exceptions import UserError
from odoo.tests import Form
from odoo.tests.common import TransactionCase


class TestEstateProperty(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Antoine Griezmann"})
        cls.property = cls.env["estate.property"].create({
            "name": "Marbella Villa",
            "expected_price": 100000,
        })

    def test_cannot_create_offer_for_sold_property(self):
        offer = self.env["estate.property.offer"].create({
            "price": 95000,
            "partner_id": self.partner.id,
            "property_id": self.property.id,
        })
        offer.action_accept()
        self.property.action_set_sold()

        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create({
                "price": 110000,
                "partner_id": self.partner.id,
                "property_id": self.property.id,
            })

    def test_cannot_sell_property_without_accepted_offer(self):
        self.env["estate.property.offer"].create({
            "price": 95000,
            "partner_id": self.partner.id,
            "property_id": self.property.id,
        })
        with self.assertRaises(UserError):
            self.property.action_set_sold()

    def test_sell_property_with_accepted_offer(self):
        offer = self.env["estate.property.offer"].create({
            "price": 95000,
            "partner_id": self.partner.id,
            "property_id": self.property.id,
        })
        offer.action_accept()
        self.property.action_set_sold()

        self.assertEqual(self.property.state, "sold")

    def test_garden_reset_onchange(self):
        with Form(self.property) as property_form:
            property_form.garden = True
            self.assertEqual(property_form.garden_area, 10)
            self.assertEqual(property_form.garden_orientation, "north")

            property_form.garden = False
            self.assertEqual(property_form.garden_area, 0)
            self.assertFalse(property_form.garden_orientation)
