from odoo.tests import TransactionCase
from odoo.exceptions import UserError


class EstateTestCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create([{"name": "Azure"}])
        cls.properties = cls.env["estate.property"].create(
            [
                {"name": "House 1", "expected_price": 100},
            ]
        )

    def test_no_create_offer_for_sold_property(self):
        """Test that no offer can be created when a property is sold"""
        offer = self.env["estate.property.offer"].create(
            [{"price": 100, "partner_id": self.partner.id, "property_id": self.properties[0].id}]
        )
        offer.action_accept()
        self.properties.action_sold()
        # Check if the property is sold
        self.assertEqual(self.properties.state, "sold")

        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create(
                [
                    {
                        "price": 110,
                        "partner_id": self.partner.id,
                        "property_id": self.properties[0].id,
                    },
                ]
            )

    def test_sold_without_offer(self):
        """Test that you can't sold property without any accepted offer"""
        self.env["estate.property.offer"].create(
            [{"price": 100, "partner_id": self.partner.id, "property_id": self.properties[0].id}]
        )
        with self.assertRaises(UserError):
            self.properties.action_sold()
