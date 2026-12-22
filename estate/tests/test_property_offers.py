from odoo import Command
from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install")
class EstateTestCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.buyer = cls.env["res.partner"].create({"name": "Test Buyer"})
        cls.sold_property = cls.env["estate.property"].create(
            {
                "name": "Sold House",
                "expected_price": 10000.00,
                "state": "new",
                "offer_ids": [
                    Command.create(
                        {
                            "price": 10000.00,
                            "status": "accepted",
                            "partner_id": cls.buyer.id,
                        },
                    ),
                ],
            },
        )
        cls.sold_property.sell_property()
        cls.new_property = cls.env["estate.property"].create(
            {"name": "House with no offer", "expected_price": 10000.00, "state": "new"},
        )

    def test_sold_property_cant_receive_new_offers(self):
        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create(
                {
                    "price": 12000.00,
                    "partner_id": self.buyer.id,
                    "property_id": self.sold_property.id,
                },
            )

    def test_property_with_no_offer_cant_be_sold(self):
        with self.assertRaises(UserError):
            self.new_property.sell_property()

    def test_garden_onchange_reset(self):
        form = Form(self.new_property)

        form.garden = True
        self.assertEqual(form.garden_area, 10)
        self.assertEqual(form.garden_orientation, "north")

        form.garden = False
        self.assertEqual(form.garden_area, 0)
        self.assertFalse(form.garden_orientation)
