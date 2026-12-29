{
    'name': 'estate',
    'version': '19.0.1.0.0',
    'description': 'Tutorial Module Estate',
    'category': 'Real Estate/Brokerage',
    'author': 'vinay',
    'license': 'LGPL-3',
    'depends': ['base'],
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/res_users_views.xml',
        'views/estate_property_menus.xml',
    ],
    'demo': [
        'data/estate_property_tag_demo.xml',
        'data/estate_property_type_demo.xml',
        'data/estate_property_demo.xml',
        'data/estate_property_offer_demo.xml',
    ]
}
