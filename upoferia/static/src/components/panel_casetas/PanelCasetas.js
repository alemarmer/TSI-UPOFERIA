/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { TarjetaKpiCasetas } from "@upoferia/components/casetas_comun/TarjetaKpiCasetas";
import { SelectorCaseta } from "@upoferia/components/casetas_comun/SelectorCaseta";
import { ProgresoInspecciones } from "@upoferia/components/progreso_inspecciones/ProgresoInspecciones";
import { RevisionesVencidas } from "@upoferia/components/revisiones_vencidas/RevisionesVencidas";
import { IncidenciasPrioridad } from "@upoferia/components/incidencias_prioridad/IncidenciasPrioridad";
import { hoy, cargarCasetas, dominioCaseta, abrirListado } from "@upoferia/components/casetas_comun/utils";

class PanelCasetas extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.state = useState({
            casetas: [],
            casetaId: false,
            kpis: {
                iCasetas: 0,
                iAforo: 0,
                iLicenciasVigentes: 0,
                iRevisionesVencidas: 0,
                iIncidenciasAbiertas: 0,
                iInspeccionesProgramadas: 0,
            },
        });

        onWillStart(async () => {
            this.state.casetas = await cargarCasetas(this.orm);
            await this.cargarKpis();
        });
    }

    dominioLicenciasVigentes() {
        const sHoy = hoy();
        return [
            ["sEstado", "=", "concedida"],
            ["dFechaConcesion", "<=", sHoy],
            ["dFechaCaducidad", ">=", sHoy],
            ...dominioCaseta("upoferia.licencia", this.state.casetaId),
        ];
    }

    dominioRevisionesVencidas() {
        return [
            ["dFechaProximaRevision", "<", hoy()],
            ...dominioCaseta("upoferia.elemento_seguridad", this.state.casetaId),
        ];
    }

    dominioIncidenciasAbiertas() {
        return [
            ["sEstado", "in", ["abierta", "en_curso"]],
            ...dominioCaseta("upoferia.incidencia", this.state.casetaId),
        ];
    }

    dominioInspeccionesProgramadas() {
        return [
            ["sEstado", "=", "programada"],
            ["dFecha", ">=", hoy()],
            ...dominioCaseta("upoferia.inspeccion", this.state.casetaId),
        ];
    }

    async cargarKpis() {
        const lCasetas = this.state.casetaId
            ? this.state.casetas.filter((oCaseta) => oCaseta.id === this.state.casetaId)
            : this.state.casetas;
        const [iLicencias, iRevisiones, iIncidencias, iInspecciones] = await Promise.all([
            this.orm.searchCount("upoferia.licencia", this.dominioLicenciasVigentes()),
            this.orm.searchCount("upoferia.elemento_seguridad", this.dominioRevisionesVencidas()),
            this.orm.searchCount("upoferia.incidencia", this.dominioIncidenciasAbiertas()),
            this.orm.searchCount("upoferia.inspeccion", this.dominioInspeccionesProgramadas()),
        ]);
        Object.assign(this.state.kpis, {
            iCasetas: lCasetas.length,
            iAforo: lCasetas.reduce((iSuma, oCaseta) => iSuma + oCaseta.iAforoAutorizado, 0),
            iLicenciasVigentes: iLicencias,
            iRevisionesVencidas: iRevisiones,
            iIncidenciasAbiertas: iIncidencias,
            iInspeccionesProgramadas: iInspecciones,
        });
    }

    async onCambiarCaseta(iCasetaId) {
        this.state.casetaId = iCasetaId;
        await this.cargarKpis();
    }

    abrirCasetas() {
        abrirListado(this.action, "Casetas", "upoferia.caseta", dominioCaseta("upoferia.caseta", this.state.casetaId));
    }

    abrirLicencias() {
        abrirListado(this.action, "Licencias vigentes", "upoferia.licencia", this.dominioLicenciasVigentes());
    }

    abrirRevisiones() {
        abrirListado(this.action, "Revisiones vencidas", "upoferia.elemento_seguridad", this.dominioRevisionesVencidas());
    }

    abrirIncidencias() {
        abrirListado(this.action, "Incidencias abiertas", "upoferia.incidencia", this.dominioIncidenciasAbiertas());
    }

    abrirInspecciones() {
        abrirListado(this.action, "Inspecciones programadas", "upoferia.inspeccion", this.dominioInspeccionesProgramadas());
    }
}

PanelCasetas.template = "owl.PanelCasetas";
PanelCasetas.components = { TarjetaKpiCasetas, SelectorCaseta, ProgresoInspecciones, RevisionesVencidas, IncidenciasPrioridad };
PanelCasetas.props = ["*"];

registry.category("actions").add("owl.action_PanelCasetas_js", PanelCasetas);
