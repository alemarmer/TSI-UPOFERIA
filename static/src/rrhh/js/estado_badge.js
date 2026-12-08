/** @odoo-module **/
// Autor: Juanjo (Personal - RRHH y Turnos)
//
// Widget de campo «upoferia_estado_badge»: enseña un campo Selection (el «estado») como una
// etiqueta de color. En modo lectura pinta la etiqueta; en modo edición enseña un desplegable
// con las opciones del campo, para que se pueda seguir cambiando el estado como siempre.
//
// Uso en una vista:   <field name="sEstado" widget="upoferia_estado_badge"/>
//
// Cómo encajan las piezas:
//   1. Este fichero define la clase del componente y la registra en registry.category("fields").
//   2. xml/estado_badge.xml es su plantilla OWL; se une a la clase por el nombre «upoferia.UpoEstadoBadge».
//   3. css/estado_badge.css pone los colores.
//   4. En la vista se activa con widget="upoferia_estado_badge".
import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

// Color de cada estado: ok = verde, warn = ámbar, ko = rojo, info = azul, muted = gris.
// Cubre los estados de Ausencia, Taquilla, Entrega de uniforme y Turno.
const COLOR_POR_ESTADO = {
    // Ausencia
    pendiente: "warn",
    aprobada: "ok",
    rechazada: "ko",
    // Taquilla
    disponible: "ok",
    ocupada: "info",
    mantenimiento: "warn",
    // Entrega de uniforme
    entregado: "info",
    devuelto: "ok",
    perdido: "ko",
    deteriorado: "warn",
    // Turno
    en_curso: "info",
    finalizado: "muted",
};

export class UpoEstadoBadge extends Component {
    static template = "upoferia.UpoEstadoBadge";
    // Un widget de campo recibe siempre las props estándar: name, record, readonly, id...
    static props = { ...standardFieldProps };

    // Valor guardado en el campo (la clave de la opción): "pendiente", "aprobada"...
    get valor() {
        return this.props.record.data[this.props.name];
    }

    // Opciones del Selection tal y como las declara el modelo: [[clave, texto], ...]
    get opciones() {
        return this.props.record.fields[this.props.name].selection || [];
    }

    // Texto legible de la opción elegida: "Pendiente", "Aprobada"...
    get etiqueta() {
        const opcion = this.opciones.find(([clave]) => clave === this.valor);
        return opcion ? opcion[1] : "";
    }

    // Color de la etiqueta; si el estado no está en la tabla, gris
    get color() {
        return COLOR_POR_ESTADO[this.valor] || "muted";
    }

    // Modo edición: al cambiar el desplegable se guarda la clave elegida en el registro
    onCambio(ev) {
        this.props.record.update({ [this.props.name]: ev.target.value || false });
    }
}

// Descriptor que Odoo lee del registro de campos: qué componente es, cómo se llama en el
// selector de widgets y con qué tipos de campo puede usarse.
export const upoEstadoBadge = {
    component: UpoEstadoBadge,
    displayName: "Estado como etiqueta de color",
    supportedTypes: ["selection"],
};

registry.category("fields").add("upoferia_estado_badge", upoEstadoBadge);
