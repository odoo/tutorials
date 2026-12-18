{
    'name': 'estate',
    'author': "Odoo",
    'depends': [
        'base',
    ],
    'application': True,
    'data': [
        'views/estate_property_views.xml',
        'views/estate_menus.xml',
        'security/ir.access.csv',
    ],
    'license': 'AGPL-3',
}
