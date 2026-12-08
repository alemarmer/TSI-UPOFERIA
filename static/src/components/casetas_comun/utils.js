/** @odoo-module **/

import { serializeDate } from "@web/core/l10n/dates";

const { DateTime } = luxon;

export function hoy() {
    return serializeDate(DateTime.local());
}

export function dentroDeAnios(iAnios) {
    return serializeDate(DateTime.local().plus({ years: iAnios }));
}

export function fecha(sValor) {
    if (!sValor) {
        return "";
    }
    const [sAnio, sMes, sDia] = sValor.slice(0, 10).split("-");
    return `${sDia}/${sMes}/${sAnio}`;
}

export function diasDesde(sValor) {
    const dFecha = DateTime.fromISO(sValor).startOf("day");
    return Math.round(DateTime.local().startOf("day").diff(dFecha, "days").days);
}

export function mensajeError(oError) {
    return (oError && oError.data && oError.data.message) || (oError && oError.message) || "Error desconocido";
}

export async function cargarCasetas(oOrm) {
    return oOrm.searchRead("upoferia.caseta", [], ["sNombre", "iAforoAutorizado"], { order: "sNombre asc" });
}

export function dominioCaseta(sModelo, iCasetaId) {
    if (!iCasetaId) {
        return [];
    }
    if (sModelo === "upoferia.incidencia") {
        return [
            "|",
            ["mobiliario_id.caseta_id", "=", iCasetaId],
            ["punto_control_id.inspeccion_id.caseta_id", "=", iCasetaId],
        ];
    }
    if (sModelo === "upoferia.caseta") {
        return [["id", "=", iCasetaId]];
    }
    return [["caseta_id", "=", iCasetaId]];
}

export function abrirListado(oAction, sNombre, sModelo, lDominio) {
    return oAction.doAction({
        type: "ir.actions.act_window",
        name: sNombre,
        res_model: sModelo,
        views: [
            [false, "list"],
            [false, "form"],
        ],
        domain: lDominio,
        target: "current",
    });
}

export function abrirFormulario(oAction, sModelo, iId) {
    return oAction.doAction({
        type: "ir.actions.act_window",
        res_model: sModelo,
        res_id: iId,
        views: [[false, "form"]],
        target: "current",
    });
}

export function imprimir(sInforme, iId) {
    window.open(`/report/pdf/${sInforme}/${iId}`, "_blank");
}
