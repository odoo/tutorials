from odoo import Command
from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase


class EstateTestCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        #  create the data for the whole class
        cls.buyer = cls.env["res.partner"].create({"name": "Test Buyer"})
        cls.properties = cls.env["estate.property"].create(
            [
                {
                    "name": "property_a",
                    "expected_price": 70000,
                    "bedrooms": 2,
                    "living_area_sqm": 20,
                    "facades": 3,
                    "status": "offer_received",
                    "buyer_id": cls.buyer.id,
                    "offer_ids": [
                        Command.create(
                            {
                                "price": 60000,
                                "status": "accepted",
                                "partner_id": cls.buyer.id,
                            },
                        ),
                    ],
                },
                {
                    "name": "property_b",
                    "expected_price": 20000,
                    "bedrooms": 1,
                    "garden_area": 30,
                    "living_area_sqm": 20,
                    "facades": 3,
                    "offer_ids": [
                        Command.create(
                            {
                                "price": 19000,
                                "status": "refused",
                                "partner_id": cls.buyer.id,
                            },
                        ),
                        Command.create(
                            {
                                "price": 18000,
                                "partner_id": cls.buyer.id,
                            },
                        ),
                    ],
                },
            ],
        )

    def test_creation_area(self):
        """Test that total_area is computed like it shoud"""
        # self.properties.living_area_sqm = 30

        # self.assertEqual(True, False)
        self.assertRecordValues(
            self.properties,
            [
                {"name": "property_a", "total_area": 20},
                {"name": "property_b", "total_area": 50},
            ],
        )

    def test_garden_onchange_fields(self):
        pr = self.properties[0]
        with Form(pr) as form:
            form.garden = True

            self.assertEqual(form.garden_area, 10)
            self.assertEqual(form.garden_orientation, "north")

            form.garden = False

            self.assertFalse(form.garden_area)
            self.assertFalse(form.garden_orientation)

    def test_create_offer_on_sold_property(self):
        """Should forbid creates an offer to sold a property"""
        property_a = next(
            (x for x in self.properties if x["name"] == "property_a"),
            None,
        )
        # sell the property
        property_a.action_sold()

        self.assertEqual(property_a.status, "sold")

        # if property_a.status != "sold":
        #     raise ValueError("Property A should have sold status!")

        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create(
                {
                    "property_id": property_a.id,
                    "price": 65000,
                    "partner_id": self.buyer.id,
                },
            )

    def test_acion_sold_without_accepted_offer(self):
        """Should not do sold action without accepted offer"""
        property_b = next(
            (x for x in self.properties if x["name"] == "property_b"),
            None,
        )
        with self.assertRaises(UserError):
            property_b.action_sold()

    def test_action_sold_happy_path(self):

        pass

    # def test_action_sell(self):
    #     for property in self.properties:
    #         property.action_sold()
    #     self.assertRecordValues(
    #         self.properties,
    #         [
    #             {"name": "ll", "status": "sold"},
    #             {"name": "mm", "status": "new"},
    #         ],
    #     )

    #     with self.assertRaises(UserError):
    #         self.properties.forbidden_action_on_sold_property()
