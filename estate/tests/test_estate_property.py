from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, new_test_user, tagged
from odoo.tests.common import TransactionCase


@tagged("-at_install", "post_install")
class TestEstateProperty(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.buyer = cls.env["res.partner"].create({'name': 'Test Buyer'})
        cls.agent = new_test_user(
            cls.env,
            login='test_estate_agent',
            groups='estate.estate_property_group_agent',
        )
        cls.prop = cls.env["estate.property"].create({
            'name': "Testing Villa",
            'expected_price': 10000,
            'living_area': 50
        })

    def test_garden_onchange(self):
        with Form(self.env["estate.property"]) as prop_form:
            prop_form.name = "Garden house"
            prop_form.expected_price = 2000
            prop_form.garden = True

            self.assertEqual(prop_form.garden_area, 10)
            self.assertEqual(prop_form.garden_orientation, 'north')

            prop_form.garden = False
            self.assertEqual(prop_form.garden_area, 0)
            self.assertFalse(prop_form.garden_orientation)

    def test_sell_without_accepted_offer_fails(self):
        with self.assertRaises(UserError):
            self.prop.action_to_sold()

    def test_accept_offer_and_sell(self):
        offer = self.env["estate.property.offer"].create({
            'property_id': self.prop.id,
            'partner_id': self.buyer.id,
            'price': 30000
        })

        self.assertEqual(self.prop.state, 'offer_received')

        offer.action_to_accept_offer()
        self.prop.action_to_sold()

        self.assertRecordValues(self.prop, [{
            'state': 'sold',
            'selling_price': 30000.0,
            'buyer_id': self.buyer.id,
        }])

    def test_cannot_delete_sold_property(self):
        offer = self.env["estate.property.offer"].create({
            'property_id': self.prop.id,
            'partner_id': self.buyer.id,
            'price': 40000
        })

        offer.action_to_accept_offer()
        self.prop.action_to_sold()

        with self.assertRaises(UserError):
            self.prop.unlink()

    def test_total_area_and_best_price(self):
        prop1 = self.env["estate.property"].create({
            'name': "Property1",
            'expected_price': 3000,
            'garden': True,
            'living_area': 20.0,
            'garden_area': 20.0,
        })
        self.assertEqual(prop1.total_area, 40.0)

        buyer2 = self.env["res.partner"].create({'name': "Test Buyer 2"})
        self.env["estate.property.offer"].create([{
            'property_id': prop1.id,
            'partner_id': self.buyer.id,
            'price': 3000
        }, {
            'property_id': prop1.id,
            'partner_id': buyer2.id,
            'price': 4000
        }])

        self.assertEqual(prop1.best_price, 4000.0)

    def test_selling_price_below_90_percent(self):
        prop1 = self.env["estate.property"].create({
            'name': "Property1",
            'expected_price': 3000,
            'garden': True,
            'living_area': 20.0,
            'garden_area': 20.0,
        })
        offer = self.env["estate.property.offer"].create({
            'property_id': prop1.id,
            'partner_id': self.buyer.id,
            'price': 1000
        })

        with self.assertRaises(ValidationError):
            offer.action_to_accept_offer()

    def test_create_an_offer_for_sold_property(self):
        prop1 = self.env["estate.property"].create({
            'name': "Property1",
            'expected_price': 3000,
            'state': 'sold',
        })

        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create({
                'property_id': prop1.id,
                'partner_id': self.buyer.id,
                'price': 1000
            })

    def test_action_to_sold_with_no_accepted_offer(self):
        prop1 = self.env["estate.property"].create({
            'name': "Property2",
            'expected_price': 3000,
            'state': 'offer_received',
        })
        self.env["estate.property.offer"].create({
            'property_id': prop1.id,
            'partner_id': self.buyer.id,
            'price': 1000
        })

        with self.assertRaises(UserError):
            prop1.action_to_sold()
