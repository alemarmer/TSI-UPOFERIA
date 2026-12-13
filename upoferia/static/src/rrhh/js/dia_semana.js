/** @odoo-module **/
// Autor: Juanjo (Personal - RRHH y Turnos)
//
// Widget de campo «upoferia_dia_semana»: enseña el día de la semana (campo Selection) como siete
// círculos L M X J V S D con el día elegido resaltado. En modo edición los círculos se pueden
// pulsar para cambiar de día.
//
// Uso en una vista:   <field name="sDiaSemana" widget="upoferia_dia_semana"/>
import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

// Letra que se dibuja para cada día. Se busca por el NOMBRE de la opción (no por su clave),
// así funciona aunque el modelo numere los días de otra forma (en Disponibilidad las claves
// son '0' a '6'). La X es la del miércoles, para no repetir la M del martes.
const LETRA_POR_DIA = {
    lunes: "L",
    martes: "M",
    miercoles: "X",
    jueves: "J",
    viernes: "V",
    sabado: "S",
    domingo: "D",
};

function letraDelDia(nombre) {
    // Quitamos las tildes para comparar: «Miércoles» → «miercoles».
    // normalize("NFD") separa la letra de su tilde y la expresión regular borra las tildes sueltas.
    const limpio = nombre.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    return LETRA_POR_DIA[limpio] || nombre.charAt(0).toUpperCase();
}

export class UpoDiaSemana extends Component {
    static template = "upoferia.UpoDiaSemana";
    static props = { ...standardFieldProps };

    // Valor guardado en el campo (la clave de la opción elegida)
    get valor() {
        return this.props.record.data[this.props.name];
    }

    // Los siete días con lo que necesita la plantilla para dibujarlos
    get dias() {
        const opciones = this.props.record.fields[this.props.name].selection || [];
        return opciones.map(([clave, nombre]) => ({
            clave,
            nombre,
            letra: letraDelDia(nombre),
            activo: clave === this.valor,
        }));
    }

    // Solo en modo edición: se guarda la clave del círculo pulsado (viaja en el atributo data-clave)
    onClickDia(ev) {
        if (this.props.readonly) {
            return;
        }
        this.props.record.update({ [this.props.name]: ev.currentTarget.dataset.clave });
    }
}

export const upoDiaSemana = {
    component: UpoDiaSemana,
    displayName: "Día de la semana (L M X J V S D)",
    supportedTypes: ["selection"],
};

registry.category("fields").add("upoferia_dia_semana", upoDiaSemana);
