{
    "name": "Real Estate",
    "depends": ["base", "mail", "website", "portal"],
    "application": True,
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/ir_sequence_data.xml",
        "views/res_users_views.xml",
        "views/estate_property_offer_wizard_views.xml",
        "views/estate_property_offer_views.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_views.xml",
        "views/estate_property_tag_views.xml",
        "views/estate_property_menus.xml",
        "views/property_page.xml",
        "data/website_menus.xml"
    ],
    "demo": [
        "data/estate_property_type_demo.xml",
        "data/estate_property_tag_demo.xml",
        "data/estate_property_demo.xml",
        "data/estate_property_offer_demo.xml",
    ],
    'assets': {
        'web.assets_backend': [
            'estate/static/src/**',
        ],
        'web.assets_frontend': [
            'estate/static/src/properties_service.js',
            'estate/static/src/properties.js',
            'estate/static/src/properties.xml',
        ],
    },
    'author': 'Hansil Chapadiya',
    'license': 'LGPL-3',
}
