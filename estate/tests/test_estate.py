from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase


class TestEstate(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.property = cls.env["estate.property"].create(
            {
                "name": "Villa Stay",
                "expected_price": 1000
            }
        )
        cls.partner = cls.env["res.partner"].create({"name": "Buyer"})

    def _create_offer(self):
        return self.env["estate.property.offer"].create({
            "property_id": self.property.id,
            "price": 5000,
            "partner_id": self.partner.id
        })

    def test_sell_without_offer_accepted(self):
        self._create_offer()
        with self.assertRaises(UserError):
            self.property.action_sold()

    def test_create_offer_on_sold_property(self):
        self._create_offer().action_accepted()
        self.assertEqual(self.property.state, "offer_accepted")
        self.property.action_sold()
        self.assertEqual(self.property.state, "sold")
        with self.assertRaises(UserError):
            self._create_offer()

    def test_garden_reset(self):
        with Form(self.property) as form:
            form.garden = True
            self.assertTrue(form.garden_area)
            self.assertTrue(form.garden_orientation)
            with self.assertLogs("odoo.tests.form.onchange", level="WARNING"):
                form.garden = False
            self.assertEqual(form.garden_area, 0)
            self.assertFalse(form.garden_orientation)
