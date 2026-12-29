{
    "name": "Real Estate",
    "version": "1.0",
    "category": "Tutorials",
    "description": """
        Real State Tutorial Module
    """,
    "installable": True,
    "application": True,
    "auto_install": False,
    "depends": [
        "base",
    ],
    "data": [
        'security/ir.model.access.csv',
        'views/res_users_views.xml',
        'views/estate_property_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_property_offers_views.xml',
        'views/estate_property_menus.xml',
    ],
    "author": "Mehul Mistry",
    "license": "LGPL-3",
}
