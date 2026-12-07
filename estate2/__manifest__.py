{
    'name': "tuto_estate_importable",
    'version': '1.0',
    'depends': ['base', 'website'],
    'author': "Dahen",
    'license': "LGPL-3",
    'category': 'Sales',
    'description': """
    Description text
    """,
    # data files always loaded at installation
    'data': [
        "models/estate2_property_type.xml",
        "models/estate2_property_tag.xml",
        "models/estate2_property.xml",
        "models/estate2_property_offer.xml",
        "controllers/estate2_controler.xml",
        "security/ir.access.csv",
        "views/estate2_property_type_views.xml",
        "views/estate2_property_tag_views.xml",
        "views/estate2_property_views.xml",
        "views/estate2_property_offer_views.xml",
        "views/estate2_property_menu.xml",
        "data/new_estate_tour.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "estate2/static/src/js/tour.js",
        ],
    },
    'application': True,
}
