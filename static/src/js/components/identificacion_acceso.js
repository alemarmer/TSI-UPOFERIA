import { Component, useState, useRef, onMounted, onWillUnmount, onWillStart } from "@odoo/owl";
import { loadJS } from "@web/core/assets";
import { useService } from "@web/core/utils/hooks";
export class IdentificacionAcceso extends Component {

    static template = "upoferia.IdentificacionAcceso";
    static props = ["*"];

    setup() {
        this.state = useState({ error: "", puntos: [], puntoId: "", resultado: null, procesando: false, camaraActiva: false, iniciando: false, facialListo: false });
        this.videoRef = useRef("video");
        this.canvasRef = useRef("canvas");
        this.intervalo = null;
        this.ultimaLectura = 0;
        this.destruido = false; // Por posibles errores cuando se cierra antes de que se carge el face-api
        this.matcher = null;
        this.detectando = false;
        this.ultimaDeteccion = 0;
        this.desconocidas = 0;

        this.orm = useService("orm");

        onWillStart(async () => {
            await loadJS("/upoferia/static/lib/jsqr/jsQR.js");
            this.cargarFaceApi(); // No uso await porque es un metodo pesado y no quiero bloquear la carga de la pagina
            this.state.puntos = await this.orm.searchRead("upoferia.control_accesos.punto_acceso", [["sTipoDispositivo", "=", "camara"]], ["sNombre"]);
            if (this.state.puntos.length) this.state.puntoId = this.state.puntos[0].id;
        });

        onMounted(async () => {
            await this.encenderCamara();
        });

        onWillUnmount(() => {
            this.apagarCamara();
            this.destruido = true;
        });
    }
    leerFrame() {
        if (this.state.procesando) return;
        if (!this.videoRef.el || !this.canvasRef.el || this.videoRef.el.readyState !== this.videoRef.el.HAVE_ENOUGH_DATA) {
            return;
        }
        const ahora = Date.now();
        if (ahora - this.ultimaLectura < 5000) {
            return;
        }
        if (this.state.resultado) {
            this.state.resultado = null;
        }
        const video = this.videoRef.el;
        const canvas = this.canvasRef.el;
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext("2d", { willReadFrequently: true })
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        const image = ctx.getImageData(0, 0, canvas.width, canvas.height);
        // Miramos si hay un código QR en la imagen usando jsQR y lo comprobamos. Si lo hay, procesamos el código QR.
        const code = jsQR(image.data, canvas.width, canvas.height, { inversionAttempts: "attemptBoth" });
        if (code && code.data) {
            this.ultimaLectura = ahora;
            this.registrar("registrar_acceso_qr", code.data);
        } else if (this.state.facialListo && !this.detectando && ahora - this.ultimaDeteccion > 600) {
            // Si no hay código QR, miramos si hay una cara usando face-api.js y la comprobamos. Si la hay, procesamos la cara.
            this.reconocerCara(canvas);


        } else {
            return;
        }
    }

    async reconocerCara(canvas) {
        this.detectando = true;
        this.ultimaDeteccion = Date.now();
        try {
            const copia = document.createElement("canvas"); // Se guarda una copia por se se sobreescribe a mitad
            copia.width = canvas.width;
            copia.height = canvas.height;
            copia.getContext("2d").drawImage(canvas, 0, 0);
            const faceapi = window.faceapi;
            const deteccion = await faceapi
                .detectSingleFace(copia, new faceapi.TinyFaceDetectorOptions())
                .withFaceLandmarks()
                .withFaceDescriptor();
            if (!deteccion || this.destruido) {
                this.desconocidas = 0;
                return;
            }
            // Sin caras registradas no hay matcher: cualquier cara detectada es desconocida
            const mejor = this.matcher ? this.matcher.findBestMatch(deteccion.descriptor) : { label: "unknown" };
            if (mejor.label === "unknown") {
                this.desconocidas += 1;
                if (this.desconocidas >= 3) { //si lo intenta alguien no reconocido no aparece nada, asi al poco de que lo intente in poco salta un no registrada
                    this.desconocidas = 0;
                    this.ultimaLectura = Date.now() - 3000; // pausa corta de 2 s
                    this.state.resultado = { ok: false, message: "Cara no reconocida o no registrada. Usa tu código QR o regístrate." };
                }
                return;
            }
            this.desconocidas = 0;

            this.ultimaLectura = Date.now();
            await this.registrar("registrar_acceso_facial", Number(mejor.label));
        } catch (error) {
            console.error(error);
        } finally {
            this.detectando = false;
        }
    }

    async registrar(metodoServidor, valor) {
        if (!this.state.puntoId) {
            this.state.resultado = { ok: false, message: "No hay ninguna camara seleccionada." };
            return;
        }
        if (this.state.procesando) return;
        this.state.procesando = true;
        try {
            this.state.resultado = await this.orm.call(
                "upoferia.control_accesos.registro_accesos", metodoServidor, [valor, Number(this.state.puntoId)]);
            if (!this.state.resultado.ok) {
                this.ultimaLectura = Date.now() + 3000;
            }
        } catch (error) {
            console.error(error);
            this.state.resultado = { ok: false, message: "Error al contactar con el servidor" };
        } finally {
            this.state.procesando = false;
        }
    }

    cerrarResultado() {
        this.state.resultado = null;
    }

    async encenderCamara() {
        if (this.stream || this.state.iniciando) {
            return;
        }
        this.state.iniciando = true;
        try {
            this.stream = await navigator.mediaDevices.getUserMedia({ video: true });
            if (this.videoRef.el) {
                this.videoRef.el.srcObject = this.stream;
            } else {
                this.stream.getTracks().forEach((track) => track.stop());
                return;
            }
            this.intervalo = clearInterval(this.intervalo);
            this.intervalo = setInterval(() => this.leerFrame(), 200);
            this.state.camaraActiva = true;
        } catch (error) {
            console.error(error);
            this.state.error = "Error al acceder a la cámara. Por favor, asegúrate de que tu cámara esté conectada y que hayas otorgado los permisos necesarios.";
        }
        finally {
            this.state.iniciando = false;
        }
    }


    apagarCamara() {
        clearInterval(this.intervalo);
        this.intervalo = null;
        if (this.stream) {
            this.stream.getTracks().forEach((track) => track.stop());
            this.stream = null;
        }
        if (this.videoRef.el) {
            this.videoRef.el.srcObject = null;
        }
        this.state.camaraActiva = false;
    }

    async cargarFaceApi() {
        try {
            await loadJS(`/upoferia/static/lib/face-api/face-api.js`);
            const faceapi = window.faceapi;
            await Promise.all([
                faceapi.nets.tinyFaceDetector.loadFromUri(`/upoferia/static/lib/face-api/models`),
                faceapi.nets.faceLandmark68Net.loadFromUri(`/upoferia/static/lib/face-api/models`),
                faceapi.nets.faceRecognitionNet.loadFromUri(`/upoferia/static/lib/face-api/models`),
            ]);

            const lista = await this.orm.call("upoferia.socios.consentimiento_biometrico", "obtener_descriptores", []);
            this.matcher = lista.length ? new faceapi.FaceMatcher(lista.map((d) => new faceapi.LabeledFaceDescriptors(String(d.persona_id), [new Float32Array(d.descriptor)])), 0.5) : null;
            if (this.destruido) return;
            this.state.facialListo = true;
        } catch (error) {
            console.error("Error al cargar face-api.js:", error);
            this.state.error = "Error al cargar la librería de reconocimiento facial.";
        }
    }
}