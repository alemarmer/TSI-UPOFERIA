/** @odoo-module **/

// Funciones comunes a los componentes OWL de Tesorería y Barra (Carlos).

const formatoEuros = new Intl.NumberFormat("es-ES", { style: "currency", currency: "EUR" });

/** 1234.5 -> "1.234,50 €" */
export function euros(valor) {
    return formatoEuros.format(valor || 0);
}

/** "2026-03-15" o "2026-03-15 10:20:00" -> "15/03/2026" */
export function fecha(valor) {
    if (!valor) {
        return "";
    }
    const [anio, mes, dia] = valor.slice(0, 10).split("-");
    return `${dia}/${mes}/${anio}`;
}

/** Texto de un error del servidor (por ejemplo, el mensaje de un ValidationError del modelo). */
export function mensajeError(error) {
    return (error && error.data && error.data.message) || (error && error.message) || "Error desconocido";
}

/** Abre el formulario estándar de un registro. */
export function abrirFormulario(action, modelo, id) {
    return action.doAction({
        type: "ir.actions.act_window",
        res_model: modelo,
        res_id: id,
        views: [[false, "form"]],
        target: "current",
    });
}

/** Abre en otra pestaña el PDF de uno de los informes QWeb del módulo. */
export function imprimir(plantilla, id) {
    window.open(`/report/pdf/upoferia.${plantilla}/${id}`, "_blank");
}

/** Mismo cálculo que upoferia.tarifa.precio_de() en Python. */
export function precioConTarifa(producto, tarifa) {
    const ajuste = tarifa ? tarifa.fPorcentajeAjuste : 0;
    return Math.round(producto.fPrecioSocio * (1 + ajuste / 100) * 100) / 100;
}
