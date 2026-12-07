{
    'name': 'Real Estate Website API',
    'author': 'Odoo S.A.',
    'license': 'OEEL-1',
    'description': """
    Allows listing of property from the website app
    """,
    'category': 'Tutorials',
    'depends': [
        'estate',
        'website',
    ],
    'data': [
        'models/model_estate_property.xml',
        'views/estate_property_views.xml',
        'security/ir.access.csv',
        'models/ir_actions_server.xml',
    ],
    'auto_install': True,
}
