from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase


class EstateTestCases(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super(EstateTestCases, cls).setUpClass()
        cls.properties = cls.env["estate.property"].create(
            {"name": "test_property", "expected_price": 1}
        )
        cls.buyer = cls.env["res.partner"].create({"name": "test"})

    def test_create_offer_sold(self):
        "test if accepting an offer and accept the sell put the status at sold"
        self.properties.state = "sold"
        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create(
                {
                    "price": 10000,
                    "partner_id": self.buyer.id,
                    "property_id": self.properties.id,
                }
            )

    def test_sell_without_offer(self):
        with self.assertRaises(UserError):
            self.properties.action_estate_property_accept()

    def test_reset_garden(self):
        with Form(self.env["estate.property"]) as property_form:
            property_form.name = "test"
            property_form.expected_price = 1

            property_form.garden = True
            self.assertEqual(property_form.garden_area, 10)
            self.assertEqual(property_form.garden_orientation, "n")

            property_form.garden = False
            self.assertEqual(property_form.garden_area, 0)
            self.assertFalse(property_form.garden_orientation)
