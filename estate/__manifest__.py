{
    "name": "Real Estate",
    "depends": ["base", "calendar", "mail","crm"],
    "application": True,
    "installable": True,
    "author": "Aditya Maurya",
    "license": "LGPL-3",
    "category": "Real Estate/Brokerage",
    "data": [
        "security/ir.model.access.csv",
        "views/estate_visitor.xml",
        "views/res_user_view.xml",
        "views/estate_property_offer.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_tag_views.xml",
        "views/estate_property_views.xml",
        "views/estate_menu.xml",
    ],
    "demo": [
        "data/estate_property_type_demo.xml",
        "data/estate_property_tag_demo.xml",
        "data/estate_property_demo.xml",
    ],
}
