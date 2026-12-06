/** @odoo-module **/

import { Component, useState } from '@odoo/owl';
import { BarraProgreso } from "@upoferia/components/tesoreria_comun/BarraProgreso";
import { euros } from "@upoferia/components/tesoreria_comun/utils";

/**
 * Componente hijo: tabla con las líneas de ingresos o de gastos de un presupuesto.
 * Tiene su propio estado (qué línea se está editando) y avisa al padre con las funciones de props.
 */
export class TablaLineas extends Component {
    setup() {
        this.state = useState({ editandoId: false, valor: 0 });
        this.euros = euros;
    }

    get total() {
        const sumar = (campo) => this.props.lineas.reduce((suma, linea) => suma + linea[campo], 0);
        return { previsto: sumar("fImportePrevisto"), realizado: sumar("fImporteRealizado"), desviacion: sumar("fDesviacion") };
    }

    /** Verde si la desviación es buena (ingresar más o gastar menos), rojo si es mala. */
    claseDesviacion(linea) {
        if (Math.abs(linea.fDesviacion) < 0.005) {
            return "text-muted";
        }
        return (linea.fDesviacion < 0) === (linea.selTipo === "ingreso") ? "upo-negativo" : "upo-positivo";
    }

    editar(linea) {
        this.state.editandoId = linea.id;
        this.state.valor = linea.fImportePrevisto;
    }

    cancelar() {
        this.state.editandoId = false;
    }

    async guardar(linea) {
        const guardado = await this.props.onGuardarPrevisto(linea, parseFloat(this.state.valor));
        if (guardado) {
            this.state.editandoId = false;
        }
    }

    teclaEdicion(ev, linea) {
        if (ev.key === "Enter") {
            this.guardar(linea);
        } else if (ev.key === "Escape") {
            this.cancelar();
        }
    }
}

TablaLineas.template = 'owl.TablaLineas';
TablaLineas.components = { BarraProgreso };
TablaLineas.props = {
    titulo: String,
    lineas: Array,
    editable: Boolean,
    imputable: Boolean,
    onGuardarPrevisto: Function,
    onImputar: Function,
    onBorrar: Function,
};
