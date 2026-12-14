// La etiqueta solo identifica un activo. La API y la sesión siguen controlando el acceso.
const DeviceQR = (() => {
    "use strict";
    const idFormat = /^[A-Za-z0-9][A-Za-z0-9._-]{0,49}$/;
    const prefix = new URL("./", location.href).href + "#qr=";
    let pending = null;

    function drawLabel(canvas, dev) {
        const id = dev.codigo_qr;
        if (!idFormat.test(id)) throw new Error("Código incompatible");
        const code = window.EcoQrCodec.qrcode(0, "M");
        code.addData(prefix + id, "Byte");
        code.make();
        const count = code.getModuleCount();
        const margin = 4; // Zona blanca de cuatro módulos por lado.
        const unit = Math.ceil(880 / (count + 2 * margin));
        const width = (count + 2 * margin) * unit;
        const ctx = canvas.getContext("2d");
        const lines = [];
        function addText(text, font) {
            ctx.font = font;
            let line = "";
            for (const ch of text) {
                if (ctx.measureText(line + ch).width > width * 0.91) {
                    lines.push({ text: line, font });
                    line = "";
                }
                line += ch;
            }
            lines.push({ text: line, font });
        }
        addText(id, "bold 48px monospace");
        addText(String(dev.modelo || "Equipo"), "40px sans-serif");
        addText("EcoRAEE Cloud · UIDE", "bold 36px sans-serif");
        canvas.width = width;
        canvas.height = width + lines.length * 58 + 24;
        ctx.fillStyle = "#fff";
        ctx.fillRect(0, 0, width, canvas.height);
        ctx.fillStyle = "#000";
        for (let row = 0; row < count; row++) {
            for (let col = 0; col < count; col++) {
                if (code.isDark(row, col)) {
                    ctx.fillRect((col + margin) * unit, (row + margin) * unit, unit, unit);
                }
            }
        }
        ctx.textAlign = "center";
        lines.forEach(({ text, font }, i) => {
            ctx.font = font;
            ctx.fillText(text, width / 2, width + 38 + i * 58);
        });
        canvas.setAttribute("aria-label", "Etiqueta de " + id + ", " + dev.modelo);
    }

    function render(dev) {
        const canvas = byId("deviceQrLabel");
        const note = byId("qrLabelNote");
        try {
            drawLabel(canvas, dev);
        } catch {
            canvas.hidden = true;
            byId("downloadQr").disabled = byId("printQr").disabled = true;
            note.textContent = "No se pudo generar la etiqueta. Puedes rastrear el código escrito.";
            return;
        }
        note.textContent = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname)
            ? "El enlace solo funciona en este equipo. Para escanearlo con un móvil, genera la etiqueta desde la web publicada."
            : "Escanea para consultar la trazabilidad. Se requiere una sesión autorizada.";
        byId("downloadQr").onclick = () => {
            const link = document.createElement("a");
            link.download = "EcoRAEE-" + dev.codigo_qr + ".png";
            link.href = canvas.toDataURL("image/png");
            link.click();
        };
        byId("printQr").onclick = () => window.print();
    }

    function parse(text, allowCode) {
        // Comparar con el prefijo exacto evita redirecciones y cruces entre entornos.
        if (text.startsWith("#qr=")) text = prefix + text.slice(4);
        if (text.startsWith(prefix)) text = text.slice(prefix.length);
        else if (!allowCode) return null;
        return idFormat.test(text) ? text : null;
    }

    function cancel() {
        pending = null;
    }

    function resume() {
        if (!pending || !ApiService.token || allowed("ROL_VISITANTE")) return;
        const id = pending;
        cancel();
        appState.trackedQr = null;
        navigateTo("traceability");
        byId("searchQrInput").value = id;
        trackDevice(id, true);
    }

    function select(id) {
        pending = id;
        if (!ApiService.token || allowed("ROL_VISITANTE")) {
            if (byId("modalLogin").classList.contains("d-none")) byId("btnSwitchSession").click();
            showToast("Inicia sesión para consultar la etiqueta.", "info");
            return;
        }
        resume();
    }

    function openLink(text) {
        const id = parse(text, false);
        if (id) return select(id);
        cancel();
        appState.trackedQr = null;
        byId("traceabilityDetails").classList.add("d-none");
        showToast("El enlace no es una etiqueta válida de este sitio.", "error");
    }

    function readFragment() {
        if (!location.hash.startsWith("#qr=")) return;
        const hash = location.hash;
        history.replaceState(history.state, "", location.pathname + location.search);
        if (document.querySelector(".modal-backdrop:not(.d-none):not(#modalLogin)")) {
            showToast("Cierra la ventana actual antes de volver a abrir la etiqueta.", "warning");
            return;
        }
        openLink(hash);
    }

    // El contador invalida permisos de cámara y lecturas de archivo que terminen tarde.
    let generation = 0;
    let timer;
    const frame = document.createElement("canvas");
    const ctx = frame.getContext("2d", { willReadFrequently: true });
    function status(message) {
        byId("qrScanStatus").textContent = message;
    }

    function stop() {
        generation++;
        clearTimeout(timer);
        const video = byId("qrCamera");
        video.srcObject?.getTracks().forEach(track => track.stop());
        video.srcObject = null;
        video.hidden = true;
        frame.width = frame.height = 0;
        byId("qrStartCamera").disabled = false;
        byId("qrPhoto").value = "";
    }

    function decode(source, width, height, limit) {
        const ratio = Math.min(1, limit / Math.max(width, height));
        frame.width = Math.max(1, Math.round(width * ratio));
        frame.height = Math.max(1, Math.round(height * ratio));
        ctx.drawImage(source, 0, 0, frame.width, frame.height);
        const pixels = ctx.getImageData(0, 0, frame.width, frame.height);
        const result = window.EcoQrCodec.jsQR(pixels.data, pixels.width, pixels.height, {
            inversionAttempts: "dontInvert"
        });
        if (!result) return false;
        const id = parse(result.data, true);
        if (!id) {
            stop();
            status("El QR no corresponde a este sitio. Verifica el entorno o escribe el código del equipo.");
            return true;
        }
        closeModal("modalQrScanner");
        select(id);
        return true;
    }

    async function startCamera() {
        stop();
        if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
            status("La cámara requiere HTTPS o localhost. También puedes leer una foto.");
            return;
        }
        const request = generation;
        const video = byId("qrCamera");
        byId("qrStartCamera").disabled = true;
        status("Permite el acceso a la cámara o elige una foto.");
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: { ideal: "environment" } }, audio: false
            });
            if (request !== generation) {
                stream.getTracks().forEach(track => track.stop());
                return;
            }
            video.srcObject = stream;
            video.hidden = false;
            await video.play();
            if (request !== generation) return;
            status("Centra el QR completo y mantén la cámara estable.");
            function scan() {
                if (request !== generation) return;
                try {
                    if (video.readyState >= 2 && decode(video, video.videoWidth, video.videoHeight, 900)) return;
                    timer = setTimeout(scan, 240);
                } catch {
                    stop();
                    status("No fue posible leer la cámara. Prueba una foto o escribe el código.");
                }
            }
            scan();
        } catch {
            if (request !== generation) return;
            stop();
            status("Cámara no disponible. Revisa los permisos o elige una foto.");
        }
    }

    async function readPhoto(file) {
        if (!file) return;
        stop();
        if (!["image/png", "image/jpeg", "image/webp"].includes(file.type) || file.size > 10 * 1024 ** 2) {
            status("Elige una imagen PNG, JPG o WebP de hasta 10 MB.");
            return;
        }
        const request = generation;
        const image = new Image();
        image.src = URL.createObjectURL(file);
        status("Leyendo la etiqueta…");
        try {
            await image.decode();
            if (request !== generation) return;
            if (!decode(image, image.naturalWidth, image.naturalHeight, 1500)) {
                status("No se detectó el QR. Prueba una foto más cercana con buena luz.");
            }
        } catch {
            if (request === generation) status("No se pudo leer la imagen. Inténtalo con otra foto.");
        } finally {
            URL.revokeObjectURL(image.src);
            frame.width = frame.height = 0;
        }
    }

    function init() {
        byId("btnScanQr").onclick = () => {
            openModal("modalQrScanner");
            status("Usa la cámara o elige una foto donde se vea la etiqueta completa.");
        };
        byId("qrStartCamera").onclick = startCamera;
        byId("qrChoosePhoto").onclick = () => byId("qrPhoto").click();
        byId("qrPhoto").onchange = event => readPhoto(event.target.files[0]);
        document.addEventListener("visibilitychange", () => {
            if (document.hidden && byId("qrStartCamera").disabled) {
                stop();
                status("Cámara en pausa. Pulsa Usar cámara para continuar.");
            }
        });
        window.addEventListener("pagehide", stop);
        window.addEventListener("hashchange", readFragment);
        readFragment();
    }

    return { init, render, stop, resume, cancel, openLink };
})();
