# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    # always loaded
    
        'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'reports/registro_xp_report.xml',
        'reports/temporada_pase_report.xml',
        'reports/clan_report.xml',
        'reports/reports.xml',
        'views/views.xml',
        'views/gamificacion/mision_view.xml',
        'views/gamificacion/mision_descubrimiento_view.xml',
        'views/gamificacion/mision_evento_view.xml',
        'views/gamificacion/mision_social_view.xml',
        'views/gamificacion/racha_view.xml',
        'views/gamificacion/recompensa_view.xml',
        'views/gamificacion/registro_xp_view.xml',
        'views/gamificacion/temporada_pase_view.xml',
        'views/gamificacion/clan_view.xml',
        'views/menu.xml',
        'demo/upoferia.gamificacion.clan.csv',
        'demo/upoferia.gamificacion.temporada_pase.csv',
        'demo/upoferia.gamificacion.recompensa.csv',
        'demo/upoferia.gamificacion.registro_xp.csv',
        'demo/upoferia.gamificacion.mision.csv',
        'demo/upoferia.gamificacion.mision_descubrimiento.csv',
        'demo/upoferia.gamificacion.mision_evento.csv',
        'demo/upoferia.gamificacion.mision_social.csv',
        'demo/upoferia.gamificacion.racha.csv',
    ],
    # only loaded in demonstration mode
    'demo': [

    ],
    'application': True,    
    'assets': {
    'web.assets_backend': [
        'upoferia/static/src/gamificacion/nivel_socio.js',
        'upoferia/static/src/gamificacion/nivel_socio.xml',
        'upoferia/static/src/gamificacion/estado_mision.js',
        'upoferia/static/src/gamificacion/estado_mision.xml',
        'upoferia/static/src/gamificacion/bonificacion_racha.js',
        'upoferia/static/src/gamificacion/bonificacion_racha.xml',
        'upoferia/static/src/gamificacion/detalle_mision.js',
        'upoferia/static/src/gamificacion/detalle_mision.xml',
        'upoferia/static/src/gamificacion/progreso_nivel.js',
        'upoferia/static/src/gamificacion/progreso_nivel.xml',
    ],
},
}

