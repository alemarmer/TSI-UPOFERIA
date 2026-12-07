/** @odoo-module **/
// Autor: Juanjo (Personal - RRHH y Turnos)
//
// Widget de campo «upoferia_duracion_barra»: enseña la duración de un turno (campo Float en horas)
// como una barra respecto al máximo de horas por día, con el texto "6 h" al lado.
// Si el campo es editable, en modo edición enseña una casilla numérica normal (en Turno la duración
// es un campo calculado, así que siempre se ve la barra).
//
// Uso en una vista:   <field name="fDuracion" widget="upoferia_duracion_barra"/>
//
// Las clases CSS de la barra (o_upo_barra...) están en css/nota_barra.css: son las mismas.
import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

// Máximo de horas que puede sumar un empleado en un día (el modelo Turno valida este mismo
// límite con MAX_HORAS_DIA en models/RRHH/turno.py)
const HORAS_MAXIMAS_DIA = 12;

export class UpoDuracionBarra extends Component {
    static template = "upoferia.UpoDuracionBarra";
    static props = { ...standardFieldProps };

    // Duración en horas (un campo Float vacío llega como 0)
    get horas() {
        return this.props.record.data[this.props.name] || 0;
    }

    // Relleno de la barra en %, entre 0 y 100
    get porcentaje() {
        return Math.min(100, Math.max(0, (this.horas / HORAS_MAXIMAS_DIA) * 100));
    }

    // Hasta 8 h: jornada normal (verde). De 8 a 10 h: larga (ámbar). Más de 10 h: excesiva (rojo)
    get color() {
        if (this.horas > 10) {
            return "ko";
        }
        return this.horas > 8 ? "warn" : "ok";
    }

    // Texto junto a la barra, con coma decimal y sin ceros de más: 6 → "6 h", 7.5 → "7,5 h"
    get texto() {
        return `${String(Math.round(this.horas * 100) / 100).replace(".", ",")} h`;
    }

    // Modo edición: se guarda el número escrito (casilla vacía = 0; si no es un número, se ignora)
    onCambio(ev) {
        const valor = ev.target.value === "" ? 0 : parseFloat(ev.target.value);
        if (!isNaN(valor)) {
            this.props.record.update({ [this.props.name]: valor });
        }
    }
}

export const upoDuracionBarra = {
    component: UpoDuracionBarra,
    displayName: "Duración como barra",
    supportedTypes: ["float"],
};

registry.category("fields").add("upoferia_duracion_barra", upoDuracionBarra);
