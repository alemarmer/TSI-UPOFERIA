/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, useState, onWillStart } from "@odoo/owl";

class ConcursosComponente extends Component {

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.model = "upoferia.concurso";

        this.state = useState({
            concursos: [],
            search: "",
            estadoFilter: "all"
        });

        onWillStart(async () => {
            await this.loadConcursos();
        });
    }

    async loadConcursos() {
        const domain = [];
        if (this.state.search) {
            domain.push(["sNombre_evento", "ilike", this.state.search]);
        }
        if (this.state.estadoFilter !== "all") {
            domain.push(["sEstado", "=", this.state.estadoFilter]);
        }

        this.state.concursos = await this.orm.searchRead(this.model, domain,
            ["sNombre_evento", "sEstado", "dFecha_hora_inicio", "iNum_participantes"],
            { order: "sNombre_evento asc" });
    }

    editConcurso(concursoId) {
        window.location.href = `/web#id=${concursoId}&model=upoferia.concurso&view_type=form`;
    }

    printConcurso(concursoId) {
        window.open(`/report/pdf/upoferia.upoferia_concurso_template/${concursoId}`, '_blank');
        this.notification.add("Informe abierto", { type: "success" });
    }

    onSearchChange(ev) {
        this.state.search = ev.target.value;
        this.loadConcursos();
    }

    onEstadoFilterChange(ev) {
        this.state.estadoFilter = ev.target.value;
        this.loadConcursos();
    }
}

ConcursosComponente.template = 'owl.ConcursosComponente';
registry.category("actions").add("owl.action_ConcursosComponente_js", ConcursosComponente);