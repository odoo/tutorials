{
    'name': "Real Estate Accounting",
    'version': '1.0',
    'author': "Odoo S.A.",
    'summary': "Estate management Accounting",
    'description': """Estate Property Accounting Module""",
    'depends': ['estate', 'account'],
    'data': [
        'report/estate_property_templates.xml',
    ],
    'category': 'Real Estate/Brokerage',
    'license': 'LGPL-3',
    'application': True,
    'installable': True
}
