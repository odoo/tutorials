{
    'name': 'Real Estate',
    'depends': ['base'],
    'data': [
        'security/ir.access.csv',
        'data/estate.property.type.csv',
        'views/estate_property_offer_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_views.xml',
        'views/res_users_views.xml',
        'views/estate_menus.xml',
    ],
    'demo': [
        'demo/estate_property_demo.xml',
        'demo/estate_property_offer_demo.xml',
    ],
    'application': True,
    'author': 'Daniel (dahaj)',
    'license': 'LGPL-3',
}
