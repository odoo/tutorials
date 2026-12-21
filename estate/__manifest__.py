{
    'name': 'Estate',
    'depends': [
        'base',
    ],
    'application': True,
    'installable': True,
    'author': 'Vukoman Pejic',
    'license': 'LGPL-3',
    'data': [
        'security/ir.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/res_users_views.xml',
        'views/estate_menus.xml',
    ],
}
