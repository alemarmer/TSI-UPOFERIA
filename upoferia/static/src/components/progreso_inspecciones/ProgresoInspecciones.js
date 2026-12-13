/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart, onWillUpdateProps } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { SelectorCaseta } from "@upoferia/components/casetas_comun/SelectorCaseta";
import { fecha, cargarCasetas, dominioCaseta, abrirFormulario, imprimir } from "@upoferia/components/casetas_comun/utils";

export class ProgresoInspecciones extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.esPantalla = Boolean(this.props.action);

        this.state = useState({
            inspecciones: [],
            casetas: [],
            casetaId: this.props.casetaId || false,
            cargando: true,
        });

        onWillStart(async () => {
            if (this.esPantalla) {
                this.state.casetas = await cargarCasetas(this.orm);
            }
            await this.cargar(this.state.casetaId);
        });

        onWillUpdateProps(async (oNuevasProps) => {
            if (!this.esPantalla) {
                this.state.casetaId = oNuevasProps.casetaId || false;
                await this.cargar(this.state.casetaId);
            }
        });
    }

    async cargar(iCasetaId) {
        this.state.cargando = true;
        const lDominio = [["sEstado", "=", "realizada"], ...dominioCaseta("upoferia.inspeccion", iCasetaId)];
        const lInspecciones = await this.orm.searchRead(
            "upoferia.inspeccion",
            lDominio,
            ["sReferencia", "caseta_id", "dFecha", "fPorcentajeSuperado"],
            { order: "dFecha desc", limit: this.esPantalla ? 20 : 6 }
        );
        this.state.inspecciones = lInspecciones.map((oInspeccion) => ({
            ...oInspeccion,
            sFecha: fecha(oInspeccion.dFecha),
            sNivel: this.nivel(oInspeccion.fPorcentajeSuperado),
        }));
        this.state.cargando = false;
    }

    nivel(fPorcentaje) {
        if (fPorcentaje >= 80) {
            return "alto";
        }
        if (fPorcentaje >= 50) {
            return "medio";
        }
        return "bajo";
    }

    async onCambiarCaseta(iCasetaId) {
        this.state.casetaId = iCasetaId;
        await this.cargar(iCasetaId);
    }

    abrir(iId) {
        abrirFormulario(this.action, "upoferia.inspeccion", iId);
    }

    imprimirActa(iId) {
        imprimir("upoferia.report_inspeccion", iId);
    }
}

ProgresoInspecciones.template = "owl.ProgresoInspecciones";
ProgresoInspecciones.components = { SelectorCaseta };
ProgresoInspecciones.props = ["*"];

registry.category("actions").add("owl.action_ProgresoInspecciones_js", ProgresoInspecciones);
