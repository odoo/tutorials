{
    'name': 'Real Estate',
    'version': '1.0',
    'depends': ['base'],
    'author': 'Pibal',
    'description': 'A cool real estate app',
    'application': True,
    'data': [
        'security/ir.access.csv',
        'views/res_users_views.xml',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_menus.xml',
    ],
    'license': 'LGPL-3',
}
