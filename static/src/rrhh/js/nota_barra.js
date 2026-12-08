/** @odoo-module **/
// Autor: Juanjo (Personal - RRHH y Turnos)
//
// Widget de campo «upoferia_nota_barra»: enseña una nota (campo Float de 0 a 10) como una barra
// de color con el número al lado. En modo edición enseña una casilla numérica normal.
//
// Uso en una vista:   <field name="fNota" widget="upoferia_nota_barra"/>
//
// Sigue el mismo esquema que el widget de estado: clase + plantilla OWL + CSS + registro en «fields».
import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

const NOTA_MAXIMA = 10;

export class UpoNotaBarra extends Component {
    static template = "upoferia.UpoNotaBarra";
    static props = { ...standardFieldProps };

    // Nota actual (un campo Float vacío llega como 0)
    get nota() {
        return this.props.record.data[this.props.name] || 0;
    }

    // Relleno de la barra en %, entre 0 y 100 aunque la nota se salga de la escala
    get porcentaje() {
        return Math.min(100, Math.max(0, (this.nota / NOTA_MAXIMA) * 100));
    }

    // Menos de 5: suspenso (rojo). De 5 a menos de 7: aprobado (ámbar). 7 o más: verde
    get color() {
        if (this.nota < 5) {
            return "ko";
        }
        return this.nota < 7 ? "warn" : "ok";
    }

    // Texto junto a la barra: "7,5 / 10"
    get texto() {
        return `${this.nota.toFixed(1).replace(".", ",")} / ${NOTA_MAXIMA}`;
    }

    // Modo edición: se guarda el número escrito (casilla vacía = 0; si no es un número, se ignora)
    onCambio(ev) {
        const valor = ev.target.value === "" ? 0 : parseFloat(ev.target.value);
        if (!isNaN(valor)) {
            this.props.record.update({ [this.props.name]: valor });
        }
    }
}

export const upoNotaBarra = {
    component: UpoNotaBarra,
    displayName: "Nota como barra",
    supportedTypes: ["float"],
};

registry.category("fields").add("upoferia_nota_barra", upoNotaBarra);
