from psycopg2 import IntegrityError

from odoo.tests import Form
from .common import BaseStateEstate
from odoo.exceptions import UserError
from odoo.tools import mute_logger
from odoo.exceptions import ValidationError


class EstateTestCase(BaseStateEstate):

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
        prop = self.properties[0]

        with self.assertRaises(ValidationError):
            prop.selling_price = 1439999

        prop.selling_price = 1440000
        self.assertEqual(prop.selling_price, 1440000)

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
            {'name': 'Central flat', 'total_area': 20},
            {'name': 'Other central flat', 'total_area': 20},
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

    # ondelete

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

    # onchange

    def test_garden_onchange(self):
        """test confirming the toggle on/off of garden correctly correct garden_area and garden_orientation"""
        prop = self.properties[0]

        with Form(prop) as prop_form:
            prop_form.garden = False
            self.assertEqual(prop_form.garden_area, 0)
            self.assertFalse(prop_form.garden_orientation)

            prop_form.garden = True
            self.assertEqual(prop_form.garden_area, 10)
            self.assertEqual(prop_form.garden_orientation, 'n')
