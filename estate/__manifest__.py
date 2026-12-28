{
    "name": "Estate",
    "version": "1.0",
    "summary": "Real Estate Management",
    "description": "Manage real estate properties",
    "author": "Guric",
    "license": "LGPL-3",
    "depends": ["base", "web"],
    "application": True,
    "data": [
        "security/ir.access.csv",
        "data/estate_property_type_data.xml",
        "views/estate_property_views.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_offer_views.xml",
        "views/estate_menus.xml",
        "views/res_users_views.xml",
    ],
}
