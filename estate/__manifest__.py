{
    'name': 'Real Estate',
    'version': '1.0',
    'depends': ['base', 'mail'],
    'author': 'Jolly Patel',
    'application': True,
    'category': 'Tutorials',
    'license': 'LGPL-3',
    'data': [
        'security/estate_security.xml',
        'security/ir.access.csv',
        'data/estate_property_type_data.xml',
        'data/estate_property_tag_data.xml',
        'data/ir_cron.xml',
        'views/res_users_views.xml',
        'views/estate_property_maintenance_views.xml',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_menus.xml',
        'wizard/estate_property_refuse_low_offer_views.xml'
    ]
}
