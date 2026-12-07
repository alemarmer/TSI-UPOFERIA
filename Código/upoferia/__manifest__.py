# -*- coding: utf-8 -*-
{
    'name': "upoferia",

    'summary': """Gestion de la feria: compras, proveedores y patrocinios""",

    'description': """Gestion de transacciones con proveedores, categorias de proveedor, marcas, patrocinios, exhibiciones, espacios publicitarios, servicios y tecnicos.""",

    'author': "TSI - UPO",
    'website': "https://www.upo.es",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    'data': [
            'security/security.xml',
            'security/ir.model.access.csv',
            'reports/compras/compras_reports.xml',
            'reports/compras/transaccion_report.xml',
            'reports/proveedores/proveedores_reports.xml',
            'reports/proveedores/proveedor_report.xml',
            'reports/patrocinios/patrocinios_reports.xml',
            'reports/patrocinios/marca_report.xml',
            'reports/patrocinios/espacio_publicitario_report.xml',
            'views/compras/tipo_transaccion_view.xml',
            'views/compras/transaccion_view.xml',
            'views/compras/linea_transaccion_view.xml',
            'views/proveedores/categoria_proveedor_view.xml',
            'views/proveedores/proveedor_view.xml',
            'views/patrocinios/marca_view.xml',
            'views/patrocinios/patrocinio_view.xml',
            'views/patrocinios/exhibicion_marca_view.xml',
            'views/patrocinios/espacio_publicitario_view.xml',
            'views/patrocinios/servicio_view.xml',
            'views/patrocinios/servicio_proveedor_view.xml',
            'views/patrocinios/tecnico_view.xml',
            'views/menu.xml',
            'views/casetaEInstalaciones/caseta_view.xml',
            'views/casetaEInstalaciones/zona_caseta_view.xml',
            'views/casetaEInstalaciones/mesa_view.xml',
            'views/casetaEInstalaciones/mobiliario_caseta_view.xml',
            'views/casetaEInstalaciones/elemento_seguridad_view.xml',
            'views/casetaEInstalaciones/licencia_view.xml',
            'views/casetaEInstalaciones/llave_view.xml',
            'views/casetaEInstalaciones/copia_llave_view.xml',
            'views/inspeccionesEIncidencias/inspector_view.xml',
            'views/inspeccionesEIncidencias/inspeccion_view.xml',
            'views/inspeccionesEIncidencias/inspeccion_inspector_view.xml',
            'views/inspeccionesEIncidencias/punto_control_view.xml',
            'views/inspeccionesEIncidencias/incidencia_view.xml',
            'views/inspeccionesEIncidencias/mantenimiento_view.xml',
            'views/menuCasetasEIncidencias.xml',
            'views/acciones_owl_casetas.xml',
            'reports/inspeccionesEIncidencias/informe_inspeccion.xml',
            'views/programacionEventos/tipo_evento_views.xml',
            'views/programacionEventos/evento_views.xml',
            'views/programacionEventos/actuacion_views.xml',
            'views/programacionEventos/reserva_views.xml',
            'views/programacionEventos/artista_views.xml',
            'views/concursos/concurso_views.xml',
            'views/caballosCarruajes/caballo_views.xml',
            'views/caballosCarruajes/carruaje_views.xml',
            'views/caballosCarruajes/salida_views.xml',
            'views/owl_views.xml',
            'views/menuEventosCaballos.xml',
            'reports/concursos/concursos_reports.xml',
            'reports/concursos/concurso_report.xml',
            'reports/caballosCarruajes/caballosCarruajes_reports.xml',
            'reports/caballosCarruajes/salida_report.xml',
            'demo/casetaEInstalaciones/upoferia.caseta.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/casetaEInstalaciones/upoferia.zona_caseta.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/casetaEInstalaciones/upoferia.mesa.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/casetaEInstalaciones/upoferia.mobiliario_caseta.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/casetaEInstalaciones/upoferia.elemento_seguridad.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/casetaEInstalaciones/upoferia.licencia.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/casetaEInstalaciones/upoferia.llave.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/programacionEventos/upoferia.tipo_evento.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/programacionEventos/upoferia.evento.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/concursos/upoferia.concurso.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/concursos/upoferia.premio.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/concursos/upoferia.jurado.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/concursos/upoferia.participacion_concurso.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/programacionEventos/upoferia.artista.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/programacionEventos/upoferia.artista_disciplina.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/programacionEventos/upoferia.actuacion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/programacionEventos/upoferia.reserva.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/caballosCarruajes/upoferia.caballo.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/caballosCarruajes/upoferia.carruaje.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/caballosCarruajes/upoferia.salida.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/compras/upoferia.tipo_transaccion.csv', # Los tipos de transaccion (PED, ALB, FAC, ABO, CON) se cargan siempre porque los necesita el modulo.
            'demo/proveedores/upoferia.categoria_proveedor.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/proveedores/upoferia.proveedor.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.servicio.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.servicio_proveedor.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.tecnico.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.marca.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.espacio_publicitario.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.exhibicion_marca.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/patrocinios/upoferia.patrocinio.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/compras/upoferia.transaccion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/compras/upoferia.linea_transaccion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/inspeccionesEIncidencias/upoferia.inspector.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/inspeccionesEIncidencias/upoferia.inspeccion.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/inspeccionesEIncidencias/upoferia.inspeccion_inspector.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/inspeccionesEIncidencias/upoferia.punto_control.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/inspeccionesEIncidencias/upoferia.incidencia.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
            'demo/inspeccionesEIncidencias/upoferia.mantenimiento.csv', # Colocar el fichero de carga aqui siempre y cuando no hayas cargado los datos demo al instalar la BD de Odoo.
        ],
    # only loaded in demonstration mode
    'demo': [
    ],
    'assets': {
        'web.assets_backend': [
            'upoferia/static/src/components/**/*',
        ],
        'web.report_assets_common': [
            'upoferia/static/src/reports/**/*',
        ],
    },
    'application': True,
}
