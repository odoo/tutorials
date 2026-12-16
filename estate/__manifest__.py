{
	'name': 'estate',
    'depends': [
        'base',
    ],
    'data': [
        'security/ir.access.csv',

        'views/estate_property_views.xml',
        'views/estate_property_menu_views.xml'
    ],
	'installable': True,
	'application': True,
}