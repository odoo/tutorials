from .common import BaseStateEstate
from odoo.exceptions import UserError

class EstatePropertyOfferTestCase(BaseStateEstate):

    # Computed
    # _compute_validity

    # Actions
    # action_set_accepted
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
        self.assertFalse(of_tb_accepted)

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
