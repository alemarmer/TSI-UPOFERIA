/** @odoo-module **/
// Autor: Juanjo (Personal - RRHH y Turnos)
//
// Panel de personal: una «acción de cliente» de Odoo, es decir, una pantalla completa hecha con un
// componente OWL en lugar de una vista de lista o de formulario. Enseña de un vistazo cuántos
// empleados hay, los turnos de hoy, las horas de la semana, las ausencias por aprobar, el estado de
// las taquillas y los uniformes sin devolver. Cada tarjeta se puede pulsar para ver el listado.
//
// Se abre desde Feria > Personal > Panel de personal (views/RRHH/panel_views.xml, etiqueta
// «upoferia_panel_personal»).
//
// Cómo funciona:
//   1. setup() pide a Odoo dos servicios con useService: «orm» (consultas al servidor) y «action»
//      (abrir otras pantallas), y crea el estado reactivo con useState: cuando cambia, el panel se
//      vuelve a dibujar solo.
//   2. onWillStart hace que el panel no se dibuje hasta tener los datos; cargar() lanza todas las
//      consultas a la vez con Promise.all.
//   3. consultar() envuelve cada consulta en un try/catch: si una falla, esa tarjeta se queda a 0,
//      arriba sale un aviso con el nombre de la consulta y el resto del panel sigue funcionando.
//   4. registry.category("actions") une el componente con el registro ir.actions.client de
//      panel_views.xml, que lleva la misma etiqueta (tag).
import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

const DIAS_CORTOS = ["L", "M", "X", "J", "V", "S", "D"];

// Texto y color de cada estado del Turno (el estado es un campo calculado: no se puede buscar por él,
// pero sí leerlo). Los colores son los de css/estado_badge.css
const ESTADO_TURNO = {
    pendiente: { texto: "Pendiente", color: "warn" },
    en_curso: { texto: "En curso", color: "info" },
    finalizado: { texto: "Finalizado", color: "muted" },
};

// «2026-12-07» a partir de una fecha del navegador (en su zona horaria)
function fechaIso(fecha) {
    const mes = String(fecha.getMonth() + 1).padStart(2, "0");
    const dia = String(fecha.getDate()).padStart(2, "0");
    return `${fecha.getFullYear()}-${mes}-${dia}`;
}

// Hora decimal de Odoo a texto: 9.5 → "09:30"
function horaTexto(valor) {
    const minutos = Math.round((valor || 0) * 60);
    const hh = String(Math.floor(minutos / 60)).padStart(2, "0");
    const mm = String(minutos % 60).padStart(2, "0");
    return `${hh}:${mm}`;
}

// Horas con coma decimal y sin ceros de más: 6 → "6", 7.5 → "7,5"
function horasTexto(valor) {
    return String(Math.round((valor || 0) * 100) / 100).replace(".", ",");
}

export class UpoPanelPersonal extends Component {
    static template = "upoferia.UpoPanelPersonal";
    // Una acción de cliente recibe props propias del cliente web (action, actionId...): se aceptan todas
    static props = ["*"];

    setup() {
        // Servicios de Odoo: «orm» hace consultas al servidor y «action» abre otras pantallas
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({
            cargando: true,
            errores: [],
            empleadosActivos: 0,
            turnosHoy: [],
            semana: [],
            ausenciasPendientes: 0,
            ausencias: [],
            taquillas: { disponible: 0, ocupada: 0, mantenimiento: 0 },
            uniformesSinDevolver: 0,
        });
        // onWillStart: el panel no se dibuja hasta que terminan las primeras consultas
        onWillStart(() => this.cargar());
    }

    // ───────── Datos ─────────

    // Ejecuta una consulta; si falla, la anota y devuelve un valor por defecto para que el resto
    // del panel siga funcionando (el detalle del error queda en la consola del navegador).
    async consultar(nombre, consulta, porDefecto) {
        try {
            return await consulta();
        } catch (error) {
            console.error(`Panel de personal: falló la consulta «${nombre}»`, error);
            this.state.errores.push(nombre);
            return porDefecto;
        }
    }

    async cargar() {
        this.state.cargando = true;
        this.state.errores = [];

        const hoy = new Date();
        const hoyIso = fechaIso(hoy);
        // Lunes y domingo de la semana actual (getDay(): domingo = 0)
        const lunes = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() - ((hoy.getDay() + 6) % 7));
        const domingo = new Date(lunes.getFullYear(), lunes.getMonth(), lunes.getDate() + 6);
        const contar = (modelo, dominio) => () => this.orm.searchCount(modelo, dominio);

        // Todas las consultas a la vez
        const [empleados, turnosHoy, turnosSemana, pendientes, ausencias, libres, ocupadas, mantenimiento, sinDevolver] =
            await Promise.all([
                this.consultar("empleados activos", contar("upoferia.rrhh.empleado", [["bActivo", "=", true]]), 0),
                this.consultar("turnos de hoy", () => this.orm.searchRead(
                    "upoferia.rrhh.turno", [["dFecha", "=", hoyIso]],
                    ["fHoraInicio", "fHoraFin", "fDuracion", "sEstado", "iNumEmpleados"],
                    { order: "fHoraInicio asc, id asc" }), []),
                this.consultar("turnos de la semana", () => this.orm.searchRead(
                    "upoferia.rrhh.turno", [["dFecha", ">=", fechaIso(lunes)], ["dFecha", "<=", fechaIso(domingo)]],
                    ["dFecha", "fDuracion"]), []),
                this.consultar("ausencias pendientes", contar("upoferia.rrhh.ausencia", [["sEstado", "=", "pendiente"]]), 0),
                this.consultar("lista de ausencias", () => this.orm.searchRead(
                    "upoferia.rrhh.ausencia", [["sEstado", "=", "pendiente"]], ["display_name"],
                    { limit: 5, order: "id desc" }), []),
                this.consultar("taquillas disponibles", contar("upoferia.rrhh.taquilla", [["sEstado", "=", "disponible"]]), 0),
                this.consultar("taquillas ocupadas", contar("upoferia.rrhh.taquilla", [["sEstado", "=", "ocupada"]]), 0),
                this.consultar("taquillas en mantenimiento", contar("upoferia.rrhh.taquilla", [["sEstado", "=", "mantenimiento"]]), 0),
                this.consultar("uniformes sin devolver", contar("upoferia.rrhh.entrega_uniforme", [["sEstado", "=", "entregado"]]), 0),
            ]);

        this.state.empleadosActivos = empleados;
        this.state.ausenciasPendientes = pendientes;
        this.state.ausencias = ausencias;
        this.state.taquillas = { disponible: libres, ocupada: ocupadas, mantenimiento };
        this.state.uniformesSinDevolver = sinDevolver;

        this.state.turnosHoy = turnosHoy.map((turno) => {
            const estado = ESTADO_TURNO[turno.sEstado] || { texto: turno.sEstado || "", color: "muted" };
            return {
                id: turno.id,
                horario: `${horaTexto(turno.fHoraInicio)} – ${horaTexto(turno.fHoraFin)}`,
                duracion: horasTexto(turno.fDuracion),
                numEmpleados: turno.iNumEmpleados,
                estadoTexto: estado.texto,
                color: estado.color,
            };
        });

        // Horas programadas por día de la semana (se suman en el navegador)
        const horasPorFecha = {};
        for (const turno of turnosSemana) {
            horasPorFecha[turno.dFecha] = (horasPorFecha[turno.dFecha] || 0) + (turno.fDuracion || 0);
        }
        const semana = DIAS_CORTOS.map((letra, i) => {
            const dia = new Date(lunes.getFullYear(), lunes.getMonth(), lunes.getDate() + i);
            const iso = fechaIso(dia);
            const horas = horasPorFecha[iso] || 0;
            return { iso, letra, numero: dia.getDate(), horas, horasTexto: horasTexto(horas), esHoy: iso === hoyIso, porcentaje: 0 };
        });
        // La barra más alta es la del día con más horas; las demás, en proporción
        const maximo = Math.max(1, ...semana.map((dia) => dia.horas));
        for (const dia of semana) {
            dia.porcentaje = Math.round((dia.horas / maximo) * 100);
        }
        this.state.semana = semana;

        this.state.cargando = false;
    }

    // ───────── Lo que dibuja la plantilla ─────────

    get fechaHoy() {
        return new Date().toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
    }

    get tarjetas() {
        return [
            { clave: "empleados", titulo: "Empleados activos", valor: this.state.empleadosActivos, icono: "fa-users" },
            { clave: "turnos", titulo: "Turnos de hoy", valor: this.state.turnosHoy.length, icono: "fa-calendar" },
            { clave: "ausencias", titulo: "Ausencias pendientes", valor: this.state.ausenciasPendientes, icono: "fa-hourglass-half" },
            { clave: "taquillas", titulo: "Taquillas libres", valor: this.state.taquillas.disponible, icono: "fa-lock" },
            { clave: "uniformes", titulo: "Uniformes sin devolver", valor: this.state.uniformesSinDevolver, icono: "fa-shopping-bag" },
        ];
    }

    get taquillasTotal() {
        const { disponible, ocupada, mantenimiento } = this.state.taquillas;
        return disponible + ocupada + mantenimiento;
    }

    // Barra de taquillas dividida en tres tramos (disponibles / ocupadas / en mantenimiento)
    get tramosTaquillas() {
        const { disponible, ocupada, mantenimiento } = this.state.taquillas;
        const total = this.taquillasTotal || 1;
        return [
            { clave: "disponible", texto: "Disponibles", color: "ok", cantidad: disponible },
            { clave: "ocupada", texto: "Ocupadas", color: "info", cantidad: ocupada },
            { clave: "mantenimiento", texto: "En mantenimiento", color: "warn", cantidad: mantenimiento },
        ].map((tramo) => ({ ...tramo, porcentaje: (tramo.cantidad / total) * 100 }));
    }

    // ───────── Botones y tarjetas ─────────

    // Qué listado abre cada tarjeta
    get destinos() {
        const hoyIso = fechaIso(new Date());
        return {
            empleados: { titulo: "Empleados activos", modelo: "upoferia.rrhh.empleado", dominio: [["bActivo", "=", true]] },
            turnos: { titulo: "Turnos de hoy", modelo: "upoferia.rrhh.turno", dominio: [["dFecha", "=", hoyIso]] },
            ausencias: { titulo: "Ausencias pendientes", modelo: "upoferia.rrhh.ausencia", dominio: [["sEstado", "=", "pendiente"]] },
            taquillas: { titulo: "Taquillas libres", modelo: "upoferia.rrhh.taquilla", dominio: [["sEstado", "=", "disponible"]] },
            uniformes: { titulo: "Uniformes sin devolver", modelo: "upoferia.rrhh.entrega_uniforme", dominio: [["sEstado", "=", "entregado"]] },
        };
    }

    // Pulsar una tarjeta: abre el listado filtrado (la clave de la tarjeta viaja en data-clave)
    onClickTarjeta(ev) {
        const destino = this.destinos[ev.currentTarget.dataset.clave];
        if (!destino) {
            return;
        }
        this.action.doAction({
            type: "ir.actions.act_window",
            name: destino.titulo,
            res_model: destino.modelo,
            views: [[false, "list"], [false, "form"]],
            domain: destino.dominio,
        });
    }

    onClickNuevoTurno() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Nuevo turno",
            res_model: "upoferia.rrhh.turno",
            views: [[false, "form"]],
        });
    }

    onClickNuevaAusencia() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Nueva ausencia",
            res_model: "upoferia.rrhh.ausencia",
            views: [[false, "form"]],
        });
    }

    // Abre el asistente del informe IF-19 (la acción se declara en cuadrante_wizard_views.xml)
    onClickCuadrante() {
        this.action.doAction("upoferia.upoferia_rrhh_cuadrante_wizard_action");
    }

    async onClickActualizar() {
        await this.cargar();
    }
}

// Las acciones de cliente se registran en la categoría «actions» con la misma etiqueta (tag)
// que lleva el registro ir.actions.client de panel_views.xml
registry.category("actions").add("upoferia_panel_personal", UpoPanelPersonal);
