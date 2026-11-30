{
    'name': 'estate',
    'version': '1.0',
    'summary': 'Sales real estates',
    'website': 'https://www.odoo.com/app/estate',
    'application': True,
    'author': 'lobas',
    'license': 'LGPL-3',
    'data': [
        'security/security.xml',
        'security/ir.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/res_users_views.xml',
        'views/estate_menus.xml',
        'data/estate.property.type.csv',
    ],
    'demo': [
        'demo/estate_property_demo.xml',
    ],
    'category': 'Real Estate/Brokerage',
}
