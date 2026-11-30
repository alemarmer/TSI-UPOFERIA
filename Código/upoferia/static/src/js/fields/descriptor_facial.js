import { Component, useState, useRef, useEffect } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { loadJS } from "@web/core/assets";
import { standardFieldProps } from "@web/views/fields/standard_field_props";


export class DescriptorFacial extends Component {
    static template = "upoferia.DescriptorFacial";
    static props = { ...standardFieldProps };

    setup() {
        this.video = useRef("video");
        this.stream = null;
        this.modelosCargados = false;
        this.state = useState({ capturando: false, cargando: false, error: "" });

        useEffect(
            (capturando) => {
                if (!capturando) {
                    return;
                }
                let cancelado = false;
                navigator.mediaDevices
                    .getUserMedia({ video: true })
                    .then((stream) => {
                        if (cancelado) {
                            stream.getTracks().forEach((t) => t.stop());
                            return;
                        }
                        this.stream = stream;
                        this.video.el.srcObject = stream;
                    })
                    .catch(() => {
                        this.state.error = "No se pudo acceder a la cámara.";
                        this.state.capturando = false;
                    });

                    return () => {
                    cancelado = true;
                    if (this.stream) {
                        this.stream.getTracks().forEach((t) => t.stop());
                        this.stream = null;
                    }
                };
            },
            () => [this.state.capturando]
        );
    }

    get tieneDatos() {
        return Boolean(this.props.record.data[this.props.name]);
    }

    get consentido() {
        return Boolean(this.props.record.data.sEstado);
    }

    async iniciarCaptura() {
        this.state.error = "";
        this.state.cargando = true;
        try {
            if (!this.modelosCargados) {
                await loadJS('/upoferia/static/lib/face-api/face-api.js');
                const faceapi = window.faceapi;
                await Promise.all([
                    faceapi.nets.tinyFaceDetector.loadFromUri('/upoferia/static/lib/face-api/models'),
                    faceapi.nets.faceLandmark68Net.loadFromUri('/upoferia/static/lib/face-api/models'),
                    faceapi.nets.faceRecognitionNet.loadFromUri('/upoferia/static/lib/face-api/models'),
                ]);
                this.modelosCargados = true;
            }
            this.state.capturando = true;
        } catch (e) {
            this.state.error = "No se pudo cargar el reconocimiento facial.";
        } finally {
            this.state.cargando = false;
        }
    }

    cancelar() {
        this.state.capturando = false;
    }

    async capturar() {
        const faceapi = window.faceapi;
        const deteccion = await faceapi
            .detectSingleFace(this.video.el, new faceapi.TinyFaceDetectorOptions())
            .withFaceLandmarks()
            .withFaceDescriptor();
        if (!deteccion) {
            this.state.error = "No se detecta ninguna cara. Colócate frente a la cámara.";
            return;
        }
        this.state.error = "";
        await this.props.record.update({
            [this.props.name]: JSON.stringify(Array.from(deteccion.descriptor)),
        });
        this.state.capturando = false;
    }
}

registry.category("fields").add("descriptor_facial", {
    component: DescriptorFacial,
    supportedTypes: ["text"],
});