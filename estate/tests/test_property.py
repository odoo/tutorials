import typing

from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase

if typing.TYPE_CHECKING:
    from estate.models.property import Property
    from estate.models.property_offer import PropertyOffer


class TestProperty(TransactionCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.property_id = typing.cast(
            'Property',
            cls.env['estate.property'],
        ).create([{
            'name': 'House',
            'expected_price': 400_000,
        }])
        cls.partner_id = cls.env['res.partner'].create([{
            'name': 'Haus Bayer',
        }])

    def test_create_offer_sold_property(self) -> None:
        property = self.property_id
        property.state = 'sold'

        self.assertRaises(
            UserError,
            self.env['estate.property.offer'].create,
            [{
                'property_id': property.id,
                'partner_id': self.partner_id.id,
                'price': 400_000,
            }],
        )

    def test_sell_property_no_offers(self) -> None:
        self.assertRaises(
            UserError,
            self.property_id.action_sold,
        )

    def test_sell_property_success(self) -> None:
        property = self.property_id
        offer = typing.cast(
            'PropertyOffer',
            self.env['estate.property.offer'],
        ).create([{
            'property_id': property.id,
            'partner_id': self.partner_id.id,
            'price': 400_000,
        }])
        offer.action_accept()
        property.action_sold()

        self.assertEqual(property.state, 'sold')

    def test_garden_uncheck_resets(self) -> None:
        property = self.property_id

        with Form(property) as form:
            form.garden = True
            self.assertEqual(form.garden_area, 10)
            self.assertEqual(form.garden_orientation, 'north')
            form.garden = False

        self.assertEqual(property.garden_area, 0)
        self.assertEqual(property.garden_orientation, False)
