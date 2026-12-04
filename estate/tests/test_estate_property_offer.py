from .common import BaseStateEstate
from odoo.exceptions import UserError


class EstatePropertyOfferTestCase(BaseStateEstate):

    # Computed
    # _compute_validity

    # Actions

    def test_action_set_accepted(self):
        """Test accepting an offer refuses competing offers and locks state transitions."""

        of_tb_accepted = self.offers[2]  # offer at 200000 on self.properties[3]
        of_tb_refused = self.offers[1]  # offer at 190000 on self.properties[3]

        # accepting than confirming the offer is correctly accepted
        of_tb_accepted.action_set_accepted()
        self.assertEqual(of_tb_accepted.state, 'accepted')
        # and other offer(s) automatically refused
        self.assertEqual(of_tb_refused.state, 'refused')

        # confirming that re-accepting an accepted offer doesn't work
        with self.assertRaises(UserError):
            of_tb_accepted.action_set_accepted()

        # confirming that a refused offer cannot be changed to accepted
        with self.assertRaises(UserError):
            of_tb_refused.action_set_accepted()

    def test_action_set_refused(self):
        """ - """
        of_tb_accepted = self.offers[2]  # offer at 200000 on self.properties[3]
        of_tb_refused = self.offers[1]  # offer at 190000 on self.properties[3]

        # refusing the offer
        of_tb_refused.action_set_refused()
        # checking if state is correct
        self.assertEqual(of_tb_refused.state, 'refused')
        # confirming other offer state is still default
        self.assertFalse(of_tb_accepted.state)

        # accepting than confirming the offer is correctly accepted
        of_tb_accepted.action_set_accepted()
        self.assertEqual(of_tb_accepted.state, 'accepted')
        # confirming refused offer is still refused (technically o.write({"state":"refused"}))
        self.assertEqual(of_tb_refused.state, 'refused')

        # checking the action cannot change a filled-up state
        with self.assertRaises(UserError):
            of_tb_accepted.action_set_refused()
        with self.assertRaises(UserError):
            of_tb_refused.action_set_refused()

    # Create
    def test_create_offer(self):
        """ testing create offer """
        prop1 = self.properties[2]  # cancelled property

        prop2 = self.properties[1]  # property with an accepted offer

        prop3 = self.properties[3]  # property with offers received
        prop4 = self.properties[4]  # new property

        # prop has an accepted offer
        with self.assertRaises(UserError):
            self.env['estate.property.offer'].create([
                {
                    'price': 110000,
                    'property_id': prop2.id,
                    'partner_id': self.buyers[0].id,
                },
            ])

        # prop sold
        prop2.action_set_sold()
        with self.assertRaises(UserError):
            self.env['estate.property.offer'].create([
                {
                    'price': 110000,
                    'property_id': prop2.id,
                    'partner_id': self.buyers[0].id,
                },
            ])

        # prop cancelled
        with self.assertRaises(UserError):
            self.env['estate.property.offer'].create([
                {
                    'price': 110000,
                    'property_id': prop1.id,
                    'partner_id': self.buyers[0].id,
                },
            ])

        # prop has already a higher offer

        with self.assertRaises(UserError):
            self.env['estate.property.offer'].create([
                {
                    'price': 110000,
                    'property_id': prop3.id,
                    'partner_id': self.buyers[0].id,
                },
            ])

        # happy path on prop with offers

        new_offer = self.env['estate.property.offer'].create([
            {
                'price': 210000,
                'property_id': prop3.id,
                'partner_id': self.buyers[0].id,
            },
        ])

        self.assertEqual(new_offer.price, 210000)
        self.assertEqual(prop3.best_price, 210000)

        # happy path on new prop

        new_offer2 = self.env['estate.property.offer'].create([
            {
                'price': 210000,
                'property_id': prop4.id,
                'partner_id': self.buyers[0].id,
            },
        ])

        self.assertEqual(new_offer2.price, 210000)
        self.assertEqual(prop4.best_price, 210000)
        self.assertEqual(prop4.state, 'offer_received')
