from odoo.tests import TransactionCase


class EstateTestCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        #  create the data for the whole class
        cls.properties = cls.env["estate.property"].create(
            [
                {
                    "name": "ll",
                    "expected_price": 70000,
                    "bedrooms": 2,
                    "living_area_sqm": 20,
                    "facades": 3,
                    "status": "sold"
                },
                {
                    "name": "mm",
                    "expected_price": 20000,
                    "bedrooms": 1,
                    "garden_area": 30,
                    "living_area_sqm": 20,
                    "facades": 3,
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
                {"name": "ll", "total_area": 20},
                {"name": "mm", "total_area": 50},
            ],
        )

    def test_action_sell(self):
        """Property which is sold cannot have a new offer"""
        self.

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
