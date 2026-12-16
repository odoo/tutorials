{
    'name': "Real Estate",
    'version': '1.0',
    'author': "Odoo S.A.",
    'summary': "Estate management",
    'description': """Estate Property Module""",
    'depends': ['base'],
    'category': 'Real Estate/Brokerage',
    'demo': [
        'data/estate_property_demo.xml'
    ],
    'data': [
        'security/estate_property_groups.xml',
        'security/ir.model.access.csv',
        'report/estate_property_templates.xml',
        'report/estate_property_reports.xml',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/res_users_views.xml',
        'views/estate_property_menus.xml',
        'data/ir_cron_data.xml'
    ],
    'license': 'LGPL-3',
    'application': True,
    'installable': True,
}
