/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, useState, onWillStart } from "@odoo/owl";

class TransaccionesComponent extends Component {
    setup() {
        this.orm = useService("orm")
        this.notification = useService("notification");
        this.model = "upoferia.transaccion"

        this.state = useState({
            transacciones: [],
            search: "",
            tipoFilter: "all"
        });

        onWillStart(async () => {
            await this.loadTransacciones();
        });
    }

    async loadTransacciones() {
        const domain = [];
        if (this.state.search) {
            domain.push(["sIdTransaccion", "ilike", this.state.search]);
        }
        if (this.state.tipoFilter !== "all") {
            domain.push(["tipo_transaccion_id.sCodigo", "=", this.state.tipoFilter]);
        }

        this.state.transacciones = await this.orm.searchRead(this.model, domain,
            ["sIdTransaccion", "tipo_transaccion_id", "proveedor_id", "sEstado", "dFechaInicial", "fImporte"],
            { order: "dFechaInicial desc" });
    }

    colorEstado(estado) {
        if (estado === "hecho" || estado === "recibido" || estado === "pagada" || estado === "vigente") {
            return "success";
        }
        if (estado === "cancelado" || estado === "vencida" || estado === "vencido" || estado === "rescindido") {
            return "danger";
        }
        return "warning";
    }

    editTransaccion(transaccionId) {
        window.location.href = `/web#id=${transaccionId}&model=upoferia.transaccion&view_type=form`;
    }

    async printTransaccion(transaccionId) {
        window.open(`/report/pdf/upoferia.upoferia_transaccion_template/${transaccionId}`, '_blank');
        this.notification.add("Informe abierto", { type: "success" });
    }

    onSearchChange(ev) {
        this.state.search = ev.target.value;
        this.loadTransacciones();
    }

    onTipoFilterChange(ev) {
        this.state.tipoFilter = ev.target.value;
        this.loadTransacciones();
    }
}

TransaccionesComponent.template = 'owl.TransaccionesComponent';
registry.category("actions").add("owl.action_TransaccionesComponent_js", TransaccionesComponent);
