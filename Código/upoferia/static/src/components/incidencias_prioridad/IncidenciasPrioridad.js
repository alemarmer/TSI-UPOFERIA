/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart, onWillUpdateProps } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { SelectorCaseta } from "@upoferia/components/casetas_comun/SelectorCaseta";
import { cargarCasetas, dominioCaseta, abrirListado } from "@upoferia/components/casetas_comun/utils";

const PRIORIDADES = [
    { sClave: "urgente", sNombre: "Urgente" },
    { sClave: "alta", sNombre: "Alta" },
    { sClave: "media", sNombre: "Media" },
    { sClave: "baja", sNombre: "Baja" },
];

export class IncidenciasPrioridad extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.esPantalla = Boolean(this.props.action);

        this.state = useState({
            barras: [],
            iTotal: 0,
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

    dominio(iCasetaId) {
        return [["sEstado", "in", ["abierta", "en_curso"]], ...dominioCaseta("upoferia.incidencia", iCasetaId)];
    }

    async cargar(iCasetaId) {
        this.state.cargando = true;
        const lGrupos = await this.orm.readGroup(
            "upoferia.incidencia",
            this.dominio(iCasetaId),
            ["sPrioridad"],
            ["sPrioridad"],
            { lazy: false }
        );
        const oRecuento = {};
        for (const oGrupo of lGrupos) {
            oRecuento[oGrupo.sPrioridad] = oGrupo.__count;
        }
        const iMaximo = Math.max(1, ...Object.values(oRecuento));
        this.state.barras = PRIORIDADES.map((oPrioridad) => {
            const iCantidad = oRecuento[oPrioridad.sClave] || 0;
            return { ...oPrioridad, iCantidad, fAncho: (iCantidad / iMaximo) * 100 };
        });
        this.state.iTotal = Object.values(oRecuento).reduce((iSuma, iValor) => iSuma + iValor, 0);
        this.state.cargando = false;
    }

    async onCambiarCaseta(iCasetaId) {
        this.state.casetaId = iCasetaId;
        await this.cargar(iCasetaId);
    }

    abrirPrioridad(oBarra) {
        const lDominio = [...this.dominio(this.state.casetaId), ["sPrioridad", "=", oBarra.sClave]];
        abrirListado(this.action, `Incidencias abiertas · ${oBarra.sNombre}`, "upoferia.incidencia", lDominio);
    }
}

IncidenciasPrioridad.template = "owl.IncidenciasPrioridad";
IncidenciasPrioridad.components = { SelectorCaseta };
IncidenciasPrioridad.props = ["*"];

registry.category("actions").add("owl.action_IncidenciasPrioridad_js", IncidenciasPrioridad);
