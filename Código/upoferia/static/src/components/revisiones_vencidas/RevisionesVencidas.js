/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onWillStart, onWillUpdateProps } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { SelectorCaseta } from "@upoferia/components/casetas_comun/SelectorCaseta";
import {
    hoy, dentroDeAnios, fecha, diasDesde, mensajeError,
    cargarCasetas, dominioCaseta, abrirFormulario,
} from "@upoferia/components/casetas_comun/utils";

export class RevisionesVencidas extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.esPantalla = Boolean(this.props.action);

        this.state = useState({
            elementos: [],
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
        const lDominio = [
            ["dFechaProximaRevision", "<", hoy()],
            ...dominioCaseta("upoferia.elemento_seguridad", iCasetaId),
        ];
        const lElementos = await this.orm.searchRead(
            "upoferia.elemento_seguridad",
            lDominio,
            ["sNumeroSerie", "sNombre", "caseta_id", "dFechaProximaRevision"],
            { order: "dFechaProximaRevision asc", limit: this.esPantalla ? 50 : 8 }
        );
        this.state.elementos = lElementos.map((oElemento) => ({
            ...oElemento,
            sFecha: fecha(oElemento.dFechaProximaRevision),
            iDiasRetraso: diasDesde(oElemento.dFechaProximaRevision),
        }));
        this.state.cargando = false;
    }

    async onCambiarCaseta(iCasetaId) {
        this.state.casetaId = iCasetaId;
        await this.cargar(iCasetaId);
    }

    async marcarRevisado(oElemento) {
        try {
            await this.orm.write("upoferia.elemento_seguridad", [oElemento.id], {
                dFechaUltimaRevision: hoy(),
                dFechaProximaRevision: dentroDeAnios(1),
            });
            this.notification.add(`${oElemento.sNumeroSerie} revisado. Próxima revisión dentro de un año.`, { type: "success" });
            await this.cargar(this.state.casetaId);
        } catch (oError) {
            this.notification.add(mensajeError(oError), { type: "danger" });
        }
    }

    abrir(iId) {
        abrirFormulario(this.action, "upoferia.elemento_seguridad", iId);
    }
}

RevisionesVencidas.template = "owl.RevisionesVencidas";
RevisionesVencidas.components = { SelectorCaseta };
RevisionesVencidas.props = ["*"];

registry.category("actions").add("owl.action_RevisionesVencidas_js", RevisionesVencidas);
