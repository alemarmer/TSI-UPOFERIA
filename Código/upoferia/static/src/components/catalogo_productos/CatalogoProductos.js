/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";
import { euros, mensajeError } from "@upoferia/components/tesoreria_comun/utils";

// Los 14 alérgenos de declaración obligatoria (igual que ALERGENOS_VALIDOS en models/tesoreria/producto.py)
const ALERGENOS = ["gluten", "crustaceos", "huevo", "pescado", "cacahuete", "soja", "lacteos", "frutos de cascara",
    "apio", "mostaza", "sesamo", "sulfitos", "altramuces", "moluscos"];

const PRODUCTO_VACIO = {
    sCodigoInterno: "", sNombre: "", tipo_producto_id: "", fPrecioSocio: 0, iXpOtorgada: 0, alergenos: [], bActivo: true,
};

/**
 * Catálogo de productos de barra (crear, editar, borrar, retirar de la venta) con una ventana modal,
 * siguiendo el ejemplo del gimnasio del EPD10. Los errores de validación del modelo se ven en la propia modal.
 */
class CatalogoProductos extends Component {
    setup() {
        this.state = useState({
            producto: { ...PRODUCTO_VACIO },
            productoList: [],
            tipoList: [],
            isEdit: false,
            activeId: false,
            filtroActivo: "activos",
            orden: "sNombre",
            ascendente: true,
            error: "",
        });
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.model = "upoferia.producto";
        this.campos = ["sCodigoInterno", "sNombre", "tipo_producto_id", "fPrecioSocio", "iXpOtorgada", "sAlergenos",
            "bActivo", "iUnidadesVendidas", "fTotalVendido"];
        this.searchInput = useRef("search-input");
        this.alergenos = ALERGENOS;
        this.euros = euros;

        onWillStart(async () => {
            await this.getAllProductos();
            // Solo los tipos sin subtipos admiten productos (_check_tipo_hoja)
            this.state.tipoList = await this.orm.searchRead("upoferia.tipo_producto", [["hijo_ids", "=", false]],
                ["sNombre", "sRuta"], { order: "sRuta" });
        });
    }

    async getAllProductos() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        const dominio = [];
        if (texto) {
            dominio.push("|", ["sNombre", "ilike", texto], ["sCodigoInterno", "ilike", texto]);
        }
        if (this.state.filtroActivo !== "todos") {
            dominio.push(["bActivo", "=", this.state.filtroActivo === "activos"]);
        }
        this.state.productoList = await this.orm.searchRead(this.model, dominio, this.campos);
    }

    // ---- Lista ----
    get productosOrdenados() {
        const signo = this.state.ascendente ? 1 : -1;
        const campo = this.state.orden;
        return [...this.state.productoList].sort((a, b) => {
            const x = campo === "tipo_producto_id" ? a[campo][1] : a[campo];
            const y = campo === "tipo_producto_id" ? b[campo][1] : b[campo];
            return (x > y ? 1 : x < y ? -1 : 0) * signo;
        });
    }

    ordenarPor(campo) {
        this.state.ascendente = this.state.orden === campo ? !this.state.ascendente : true;
        this.state.orden = campo;
    }

    iconoOrden(campo) {
        if (this.state.orden !== campo) {
            return "fa-sort text-muted";
        }
        return this.state.ascendente ? "fa-sort-asc" : "fa-sort-desc";
    }

    async cambiarFiltro(ev) {
        this.state.filtroActivo = ev.target.value;
        await this.getAllProductos();
    }

    async searchProductos(ev) {
        if (!ev || ev.key === "Enter") {
            await this.getAllProductos();
        }
    }

    // ---- Modal ----
    addProducto() {
        this.resetForm();
        this.state.activeId = false;
        this.state.isEdit = false;
    }

    editProducto(producto) {
        this.state.error = "";
        this.state.activeId = producto.id;
        this.state.isEdit = true;
        this.state.producto = {
            sCodigoInterno: producto.sCodigoInterno,
            sNombre: producto.sNombre,
            tipo_producto_id: producto.tipo_producto_id[0],
            fPrecioSocio: producto.fPrecioSocio,
            iXpOtorgada: producto.iXpOtorgada,
            alergenos: (producto.sAlergenos || "").split(",").map((a) => a.trim().toLowerCase()).filter((a) => a),
            bActivo: producto.bActivo,
        };
    }

    tieneAlergeno(alergeno) {
        return this.state.producto.alergenos.includes(alergeno);
    }

    cambiarAlergeno(alergeno) {
        const lista = this.state.producto.alergenos;
        this.state.producto.alergenos = lista.includes(alergeno)
            ? lista.filter((a) => a !== alergeno)
            : [...lista, alergeno];
    }

    async saveProducto() {
        const datos = {
            sCodigoInterno: this.state.producto.sCodigoInterno.trim().toUpperCase(),
            sNombre: this.state.producto.sNombre.trim(),
            tipo_producto_id: parseInt(this.state.producto.tipo_producto_id) || false,
            fPrecioSocio: parseFloat(this.state.producto.fPrecioSocio) || 0,
            iXpOtorgada: parseInt(this.state.producto.iXpOtorgada) || 0,
            sAlergenos: this.state.producto.alergenos.join(", "),
            bActivo: this.state.producto.bActivo,
        };
        if (!datos.sCodigoInterno || !datos.sNombre || !datos.tipo_producto_id) {
            this.state.error = "El código, el nombre y el tipo son obligatorios.";
            return;
        }

        try {
            if (!this.state.isEdit) {
                await this.orm.create(this.model, [datos]);
            } else {
                await this.orm.write(this.model, [this.state.activeId], datos);
            }
        } catch (error) {
            // La modal se queda abierta con el motivo (código mal formado, precio de más de 500 €...)
            this.state.error = mensajeError(error);
            return;
        }

        const closeBtn = document.querySelector('#modalCatalogoProductos [data-bs-dismiss="modal"]');
        if (closeBtn) {
            closeBtn.click();
        }
        this.notification.add(`Producto «${datos.sNombre}» guardado.`, { type: "success" });
        this.resetForm();
        await this.getAllProductos();
    }

    resetForm() {
        this.state.producto = { ...PRODUCTO_VACIO, alergenos: [] };
        this.state.error = "";
    }

    // ---- Acciones de cada fila ----
    async deleteProducto(producto) {
        if (!window.confirm(`¿Borrar «${producto.sNombre}»?`)) {
            return;
        }
        try {
            await this.orm.unlink(this.model, [producto.id]);
            this.notification.add(`«${producto.sNombre}» borrado.`, { type: "success" });
        } catch (error) {
            // Por ejemplo: ya se ha vendido y solo se puede retirar de la venta
            this.notification.add(mensajeError(error), { type: "danger", title: producto.sNombre });
        }
        await this.getAllProductos();
    }

    async cambiarVenta(producto) {
        try {
            await this.orm.call(this.model, producto.bActivo ? "btn_desactivar" : "btn_activar", [[producto.id]]);
            this.notification.add(`«${producto.sNombre}» ${producto.bActivo ? "retirado de" : "puesto a"} la venta.`,
                { type: "info" });
        } catch (error) {
            this.notification.add(mensajeError(error), { type: "danger", title: producto.sNombre });
        }
        await this.getAllProductos();
    }
}

CatalogoProductos.template = 'owl.CatalogoProductos';
registry.category('actions').add('owl.action_CatalogoProductos_js', CatalogoProductos);
