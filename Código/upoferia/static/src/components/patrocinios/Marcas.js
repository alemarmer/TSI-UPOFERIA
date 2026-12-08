/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, useState, onWillStart } from "@odoo/owl";

class MarcasComponent extends Component {
    setup() {
        this.orm = useService("orm")
        this.notification = useService("notification");
        this.model = "upoferia.marca"

        this.state = useState({
            marcas: [],
            search: "",
            patrocinioFilter: "all"
        });

        onWillStart(async () => {
            await this.loadMarcas();
        });
    }

    async loadMarcas() {
        const domain = [];
        if (this.state.search) {
            domain.push(["sNombre", "ilike", this.state.search]);
        }
        if (this.state.patrocinioFilter === "con") {
            domain.push(["patrocinio_ids", "!=", false]);
        }

        this.state.marcas = await this.orm.searchRead(this.model, domain,
            ["sNombre", "sColorCorporativo", "proveedor_id"],
            { order: "sNombre asc" });
    }

    editMarca(marcaId) {
        window.location.href = `/web#id=${marcaId}&model=upoferia.marca&view_type=form`;
    }

    async printMarca(marcaId) {
        window.open(`/report/pdf/upoferia.upoferia_marca_template/${marcaId}`, '_blank');
        this.notification.add("Informe abierto", { type: "success" });
    }

    onSearchChange(ev) {
        this.state.search = ev.target.value;
        this.loadMarcas();
    }

    onPatrocinioFilterChange(ev) {
        this.state.patrocinioFilter = ev.target.value;
        this.loadMarcas();
    }
}

MarcasComponent.template = 'owl.MarcasComponent';
registry.category("actions").add("owl.action_MarcasComponent_js", MarcasComponent);
