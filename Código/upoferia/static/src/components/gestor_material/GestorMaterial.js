/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class GestorMaterial extends Component {
    setup() {
        this.state = useState({
            material: { sCodigoInterno: "", sNombre: "", categoria_material_id: "", iCantidadTotal: "1" },
            materialList: [],
            categoriaList: [],
            isEdit: false,
            activeId: false,
        })
        this.orm = useService("orm")
        this.model = "upoferia.material.material"
        this.campos = ["sCodigoInterno", "sNombre", "categoria_material_id", "iCantidadTotal"]
        this.searchInput = useRef("search-input")

        onWillStart(async () => {
            await this.getAllMateriales()
            this.state.categoriaList = await this.orm.searchRead("upoferia.material.categoria_material", [], ["sNombre"])
        })
    }

    async getAllMateriales() {
        this.state.materialList = await this.orm.searchRead(this.model, [], this.campos)
    }

    addMaterial() {
        this.resetForm()
        this.state.activeId = false
        this.state.isEdit = false
    }

    editMaterial(material) {
        this.state.activeId = material.id
        this.state.isEdit = true
        this.state.material = {
            sCodigoInterno: material.sCodigoInterno,
            sNombre: material.sNombre,
            categoria_material_id: material.categoria_material_id[0],
            iCantidadTotal: material.iCantidadTotal,
        }
    }

    async saveMaterial() {
        const datos = {
            sCodigoInterno: this.state.material.sCodigoInterno,
            sNombre: this.state.material.sNombre,
            categoria_material_id: parseInt(this.state.material.categoria_material_id),
            iCantidadTotal: parseInt(this.state.material.iCantidadTotal),
        }

        if (!this.state.isEdit) {
            await this.orm.create(this.model, [datos])
        } else {
            await this.orm.write(this.model, [this.state.activeId], datos)
        }

        const closeBtn = document.querySelector('#modalGestorMaterial [data-bs-dismiss="modal"]');
        if (closeBtn) closeBtn.click();

        this.resetForm()
        await this.getAllMateriales()
    }

    resetForm() {
        this.state.material = { sCodigoInterno: "", sNombre: "", categoria_material_id: "", iCantidadTotal: "1" }
    }

    async deleteMaterial(material) {
        await this.orm.unlink(this.model, [material.id])
        await this.getAllMateriales()
    }

    async searchMateriales() {
        const text = this.searchInput.el.value
        this.state.materialList = await this.orm.searchRead(this.model, [['sNombre', 'ilike', text]], this.campos)
    }

    async updateCantidad(e, material) {
        await this.orm.write(this.model, [material.id], { iCantidadTotal: parseInt(e.target.value) })
        await this.getAllMateriales()
    }
}

GestorMaterial.template = 'owl.GestorMaterial';
registry.category('actions').add('owl.action_GestorMaterial_js', GestorMaterial);
