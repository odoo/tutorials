{
    'name': 'Real Estate',
    'author': 'Odoo S.A.',
    'license': 'OEEL-1',
    'description': """
    Real Estate Application
    """,
    'category': 'Tutorials',
    'depends': [
        'base_automation',
        'contacts',
        'sale',
        'sales_team'
    ],
    'data': [
        'models/ir_model.xml',
        'models/model_estate_property_type.xml',
        'models/model_estate_property_tag.xml',
        'models/model_estate_property_offer.xml',
        'models/model_estate_property.xml',
        'models/ir_model_fields.xml',
        'models/ir_actions_server.xml',

        'views/ir_ui_view.xml',
        'models/base_automation.xml',

        'security/ir.access.csv',

        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_views.xml',
        'views/estate_menu_views.xml',

        'data/x_estate_property_type.xml',
        'data/x_estate_property_tag.xml',
        'data/estate_tour.xml',
    ],
    "assets": {
        "web.assets_backend": [
            "estate/static/src/js/tour.js",
        ],
    },
    'application': True,
}
