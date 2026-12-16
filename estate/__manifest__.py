{

    'name': 'Real Estate',
    'version': '1.0',
    'depends': ['base'],
    'author': 'ansad',
    'application': True,
    'description': """
        This is a new module invented by ansad for tutorial purposes. I am excited to make my first odoo module
    """,
    'data': [
        'security/ir.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_view_form_test.xml',
        'views/estate_menus.xml'
    ]
}