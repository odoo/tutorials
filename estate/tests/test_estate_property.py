from odoo.tests import TransactionCase
from odoo.exceptions import UserError
from psycopg2 import IntegrityError
from odoo.tools import mute_logger
from odoo.exceptions import ValidationError


class EstateTestCase(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super(EstateTestCase, cls).setUpClass()

        cls.buyers = cls.env['res.partner'].create([
            {'name': 'Buyer 1'},
            {'name': 'Buyer 2'},
        ])

        cls.property_types = cls.env['estate.property.type'].create([
            {
                'name': 'House'
            },
            {
                'name': 'Mobile Home'
            },
            {
                'name': 'Flat'
            }
        ])

        cls.properties = cls.env['estate.property'].create([
            {
                'name': 'Big Villa',
                'property_type': cls.property_types[0].id,
                'postcode': '12345',
                'date_availability': '2026-06-01',
                'expected_price': 1600000,
                'bedrooms': 6,
                'living_area': 100,
                'facades': 4,
                'garage': True,
                'garden': True,
                'garden_area': 100,
                'garden_orientation': 's',
            },
            {
                'name': 'Trailer home',
                'property_type': cls.property_types[1].id,
                'postcode': '54321',
                'date_availability': '2026-06-01',
                'expected_price': 10000,
                'bedrooms': 1,
                'living_area': 50,
                'facades': 4,
                'garage': False,
                'garden': False,
            },
            {
                'name': 'Big Villa 2',
                'property_type': cls.property_types[0].id,
                'postcode': '12345',
                'date_availability': '2026-06-01',
                'expected_price': 1600000,
                'bedrooms': 6,
                'living_area': 100,
                'facades': 4,
                'state': 'cancelled',
                'garage': True,
                'garden': True,
                'garden_area': 100,
                'garden_orientation': 's',
            },
        ])

        cls.offers = cls.env['estate.property.offer'].create([
            {
                'price': 100000,
                'property_id': cls.properties[1].id,
                'partner_id': cls.buyers[0].id,
            }
        ])

        cls.offers[0].action_set_accepted()

    # SQL CONSTRAINTS

    def test_sql_constraint_positive_expected_price(self):
        """Checking the constraint for positive expected price"""
        with self.assertRaises(IntegrityError), self.cr.savepoint(), mute_logger('odoo.sql_db'):
            self.properties[0].expected_price = -500

    def test_sql_constraint_positive_selling_price(self):
        """Ensure PostgreSQL enforces selling_price >= 0 independently of Python constraints."""
        # need to test the constraint with an sql request to dodge the at least 90% of the expected price rule
        with self.assertRaises(IntegrityError), self.cr.savepoint(), mute_logger('odoo.sql_db'):
            self.env.cr.execute(
                "UPDATE estate_property SET selling_price = -500 WHERE id = %s",
                [self.properties[0].id],
            )

    # PYTHON CONSTRAINTS

    def test_selling_price_constraint(self):
        """Test that selling_price cannot be lower than 90% of expected_price."""
        prop = self.properties[0]  # expected_price = 1,600,000 -> seuil 90% = 1,440,000

        # 1. En dessous de 90% -> doit bloquer
        with self.assertRaises(ValidationError):
            prop.selling_price = 1439999

        # 2. Exactement à 90% -> doit passer
        prop.selling_price = 1440000
        self.assertEqual(prop.selling_price, 1440000)

        # 3. Remise à 0 (bien non vendu) -> doit passer grâce à filtered("selling_price")
        prop.selling_price = 0
        self.assertEqual(prop.selling_price, 0)

    # COMPUTED FIELDS

    def test_creation_area(self):
        """Test that the total_area is computed like it should."""
        self.properties.living_area = 20
        self.assertRecordValues(self.properties, [
            {'name': 'Big Villa', 'total_area': 120},
            {'name': 'Trailer home', 'total_area': 20},
            {'name': 'Big Villa 2', 'total_area': 120},
        ])

    # ACTIONS

    def test_action_set_sold_on_no_accepted_offer(self):
        """Test to verify that no property can be sold without an accepted offer"""
        prop = self.properties[0]
        with self.assertRaises(UserError):
            prop.action_set_sold()
        prop2 = self.properties[1]
        prop2.action_set_sold()
        self.assertEqual(prop.state, 'new')
        self.assertEqual(prop2.state, 'sold')

    def test_action_set_sold_on_cancelled_property(self):
        """Test that states is corectly checked before setting it to sold."""
        prop = self.properties[0]
        prop.state = 'cancelled'
        with self.assertRaises(UserError):
            prop.action_set_sold()

    def test_action_set_cancelled_on_sold_property(self):
        """Test to asser that a sold property cannot be cancelled"""
        prop = self.properties[1]
        prop.action_set_sold()
        self.assertEqual(prop.state, 'sold')
        with self.assertRaises(UserError):
            prop.action_set_cancelled()

    # EstateProperty._unlink_if_not_new_or_cancelled

    def test_delete_property_with_offers(self):
        """test confirming that properties with offers cannot get deleted"""
        with self.assertRaises(UserError):
            self.properties[1].unlink()

    def test_delete_sold_property(self):
        """test confirming that sold properties cannot get deleted"""
        prop = self.properties[1]
        prop.action_set_sold()
        with self.assertRaises(UserError):
            prop.unlink()

    def test_delete_new_property(self):
        """test confirming that new properties can get deleted"""
        prop = self.properties[0]
        prop.unlink()
        self.assertFalse(prop.exists())

    def test_delete_cancelled_property(self):
        """test confirming that cancelled properties can get deleted"""
        prop = self.properties[0]
        prop.action_set_cancelled()
        prop.unlink()
        self.assertFalse(prop.exists())
