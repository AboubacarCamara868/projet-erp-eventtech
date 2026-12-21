{
    'name': 'EventTech',
    'version': '19.0.1.0.0',
    'summary': 'Sponsors, intervenants, stands et contrôle d\'accès',
    'category': 'Marketing/Events',
    'depends': ['base', 'event'],
    'data': [
        'security/ir.model.access.csv',
        'views/sponsor_views.xml',
        'views/speaker_views.xml',
        'views/menus.xml',
        'security/stand_security.xml',
        'views/stand_views.xml',
        'views/access_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}