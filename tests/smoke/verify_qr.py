"""Prueba de lectura del portal local con el inventario de desarrollo y un auditor."""
import io
import os
from getpass import getpass
from urllib.parse import urlsplit

import pypdfium2 as pdfium
import zxingcpp
from PIL import Image
from playwright.sync_api import expect, sync_playwright


def decoded(image):
    codes = zxingcpp.read_barcodes(image)
    assert len(codes) == 1, f"Se esperaba una sola etiqueta, se detectaron {len(codes)}"
    return codes[0].text


def login(page, user, password):
    page.fill("#loginUsername", user)
    page.fill("#loginPassword", password)
    page.click("#btnSubmitLogin")
    expect(page.locator("#modalLogin")).to_be_hidden(timeout=12000)


def verify(page, base, user, password):
    errors = []
    evidence_uploads = []
    page.on("request", lambda req: evidence_uploads.append(req.url) if "/evidences/upload/" in req.url else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://fonts.**", lambda route: route.abort())
    page.goto(base, wait_until="domcontentloaded")
    page.click("#btnSwitchSession")
    login(page, user, password)
    page.click(".nav-item[data-view=devices]")
    for identifier in ["QR-UIDA-PC-001", "QR-UIDA-NET-004"]:
        page.fill("#filterSearch", identifier)
        page.locator("#view-devices tr").filter(has_text=identifier).get_by_text("Detalle y QR").click()
        label = page.locator("#deviceQrLabel")
        expected = base + "#qr=" + identifier
        assert decoded(Image.open(io.BytesIO(label.screenshot()))) == expected
        with page.expect_download() as result:
            page.click("#downloadQr")
        png = result.value.path().read_bytes()
        assert decoded(Image.open(io.BytesIO(png))) == expected
        with pdfium.PdfDocument(page.pdf(format="A4")) as pdf:
            assert len(pdf) == 1
            assert decoded(pdf[0].render(scale=2).to_pil()) == expected
        page.keyboard.press("Escape")
        print(identifier, "pantalla, PNG y PDF legibles")

    # Un navegador nuevo solo puede acceder al expediente después de autenticarse.
    page.goto("about:blank")
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(expected, wait_until="domcontentloaded")
    expect(page.locator("#modalLogin")).to_be_visible()
    expect(page.locator("#traceabilityDetails")).to_be_hidden()
    login(page, user, password)
    summary = page.locator("#deviceSummaryBox")
    expect(summary).to_contain_text(identifier)
    expect(page.locator("#transitionStateForm")).to_be_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    summary.get_by_text("Ver etiqueta QR").click()
    label = page.locator("#deviceQrLabel")
    assert decoded(Image.open(io.BytesIO(label.screenshot()))) == expected
    page.keyboard.press("Escape")
    search = page.locator("#searchQrInput")
    for invalid in [base + "#qr=SN-DELL-9001", "https://example.invalid/#qr=QR-UIDA-PC-001", base + "#qr=../"]:
        search.fill(invalid)
        search.press("Enter")
        expect(page.locator("#traceabilityDetails")).to_be_hidden()
        assert page.url == base
    search.fill("SN-DELL-9001")
    search.press("Enter")
    expect(summary).to_contain_text("QR-UIDA-PC-001")
    print("Acceso tras login, móvil, serie manual, QR inexistente y origen inválido verificados")

    page.click("#btnScanQr")
    page.evaluate("""() => {
        navigator.mediaDevices.getUserMedia = async () => { throw new Error("Permiso denegado"); };
    }""")
    page.click("#qrStartCamera")
    expect(page.locator("#qrScanStatus")).to_contain_text("Cámara no disponible")
    page.set_input_files("#qrPhoto", {"name": "err.png", "mimeType": "image/png", "buffer": b"invalid"})
    expect(page.locator("#qrScanStatus")).to_contain_text("No se pudo leer")
    page.set_input_files("#qrPhoto", {"name": "qr.png", "mimeType": "image/png", "buffer": png})
    expect(summary).to_contain_text(identifier)
    expect(page.locator("#modalQrScanner")).to_be_hidden()

    # Una cámara simulada entrega fotogramas reales del lienzo a jsQR.
    search.fill("QR-UIDA-PC-001")
    search.press("Enter")
    expect(summary).to_contain_text("QR-UIDA-PC-001")
    page.click("#btnScanQr")
    page.evaluate("""() => {
        navigator.mediaDevices.getUserMedia = async () => {
            const label = document.querySelector("#deviceQrLabel");
            const stream = label.captureStream(10);
            window.cameraTrack = stream.getVideoTracks()[0];
            label.getContext("2d").drawImage(label, 0, 0);
            return stream;
        };
    }""")
    page.click("#qrStartCamera")
    expect(page.locator("#modalQrScanner")).to_be_hidden(timeout=8000)
    expect(summary).to_contain_text(identifier)
    assert page.evaluate("window.cameraTrack.readyState === 'ended'")
    # Aceptar un permiso tarde, tras cerrar con Escape, debe parar también la cámara.
    page.click("#btnScanQr")
    page.evaluate("""() => {
        navigator.mediaDevices.getUserMedia = () => new Promise(resolve => {
            window.grantLater = () => {
                const stream = document.querySelector("#deviceQrLabel").captureStream(10);
                window.lateTrack = stream.getVideoTracks()[0];
                resolve(stream);
            };
        });
    }""")
    page.click("#qrStartCamera")
    page.keyboard.press("Escape")
    page.evaluate("window.grantLater()")
    page.wait_for_function("window.lateTrack.readyState === 'ended'")
    page.wait_for_load_state("networkidle")
    assert not evidence_uploads, "El lector intentó subir una foto como evidencia"
    assert not errors, errors
    print("Foto, error de cámara, vídeo simulado y liberación de la cámara verificados")


if __name__ == "__main__":
    url = os.environ.get("ECO_QR_LOCAL", "http://127.0.0.1:8080/app/")
    if urlsplit(url).hostname not in ("localhost", "127.0.0.1") or not url.endswith("/app/"):
        raise ValueError("Usa la URL local del gateway con /app/ al final")
    username = os.environ.get("ECO_QR_AUDITOR") or input("Usuario auditor de desarrollo: ")
    secret = os.environ.get("ECO_QR_PASSWORD") or getpass("Contraseña local: ")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.environ.get("ECO_QR_BROWSER", "chrome") or None)
        verify(browser.new_page(), url, username, secret)
        browser.close()
