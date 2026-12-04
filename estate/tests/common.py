from odoo.tests import TransactionCase


class BaseStateEstate(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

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
            {
                'name': 'Central flat',
                'property_type': cls.property_types[2].id,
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
                'name': 'Other central flat',
                'property_type': cls.property_types[2].id,
                'postcode': '54321',
                'date_availability': '2026-06-01',
                'expected_price': 10000,
                'bedrooms': 1,
                'living_area': 50,
                'facades': 4,
                'garage': False,
                'garden': False,
            },
        ])

        cls.offers = cls.env['estate.property.offer'].create([
            {
                'price': 100000,
                'property_id': cls.properties[1].id,
                'partner_id': cls.buyers[0].id,
            },
            {
                'price': 190000,
                'property_id': cls.properties[3].id,
                'partner_id': cls.buyers[0].id,
            },
            {
                'price': 200000,
                'property_id': cls.properties[3].id,
                'partner_id': cls.buyers[0].id,
            }
        ])

        cls.offers[0].action_set_accepted()
