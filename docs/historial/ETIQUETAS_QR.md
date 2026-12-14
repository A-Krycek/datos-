# Etiquetas QR de EcoRAEE Cloud

Revisión del 13 de diciembre de 2026 sobre la base [394a3d0](https://github.com/A-Krycek/datos-/commit/394a3d087e261d722966d8456651aa0589649951). La ficha anterior dibujaba cuatro cuadros idénticos y mostraba el identificador como texto. Ahora cada ficha genera una etiqueta que se puede leer con un decodificador QR independiente.

## Demostración en dos minutos

[Descargar el PNG de ejemplo para la instalación local](QR_EJEMPLO_LOCAL_PC_001.png). Se generó con los datos de desarrollo, simulando la dirección local predeterminada. El lector independiente recuperó `http://127.0.0.1:8080/app/#qr=QR-UIDA-PC-001`. Para repetirlo, abre el portal con esa dirección base y usa **Leer una foto**. El equipo de ejemplo debe existir en esa instalación.

1. Abre **Catálogo de Dispositivos → Detalle y QR**. Para un alta nueva registra el equipo con foto. La ficha se abre al terminar el guardado si el inventario se pudo actualizar.
2. Comprueba el identificador y el modelo impresos. Usa **Descargar PNG** o **Imprimir etiqueta**. La vista de impresión reserva 76 mm de ancho a la etiqueta. Comprueba el tamaño antes de imprimir en papel.
3. Abre **Trazabilidad Ininterrumpida → Escanear QR**. Elige **Leer una foto** y selecciona el PNG guardado. También puedes usar **Usar cámara** con permiso en HTTPS o localhost. La lectura de archivo acepta PNG, JPEG o WebP de hasta 10 MiB y se realiza en el navegador. El alta de evidencia mantiene su propio límite de 5 MiB.
4. Prueba con dos etiquetas diferentes. El código del expediente debe cambiar con cada lectura. Si un lector de mano emula el teclado, pega el enlace completo en el buscador y presiona Enter.
5. Para probar desde un teléfono genera la etiqueta en la web HTTPS publicada. Al abrirla en una ventana privada se pide una sesión. Un auditor puede consultar sin modificar el estado. Si se cancela el acceso, se descarta la consulta pendiente.

Una etiqueta de `127.0.0.1` abre el dispositivo desde el que se escanea. Si cambia el dominio del portal, comprueba las etiquetas que ya estaban impresas antes de retirar la dirección anterior.

## Decisiones y límites

| Decisión | Motivo y forma de verificarla |
|---|---|
| Mantener `codigo_qr` y el esquema v005 | Las fichas antiguas válidas pueden generar etiquetas sin migración ni renumeración. El botón de generación usa un sufijo aleatorio de ocho dígitos hexadecimales. La base mantiene la restricción de unicidad. |
| Codificar el enlace del portal con `#qr=IDENTIFICADOR` | El fragmento omite tokens, datos del usuario y fotos. El modelo aparece en el texto visible de la etiqueta. El identificador también es visible y debe tratarse como tal. |
| Buscar por código exacto en el inventario autorizado | Evita abrir otro equipo si su serie coincide con el código. La búsqueda manual por serie se conserva. El lector interno rechaza enlaces ajenos al portal y no ejecuta direcciones recibidas. |
| Separar lectura y evidencia | La cámara se pide al pulsar el botón. Al terminar, cerrar o cambiar de pestaña se liberan los recursos. Nginx permite cámara al propio sitio y mantiene micrófono y ubicación desactivados. Una imagen seleccionada para escanear no se envía al servicio de evidencias. |
| Comprobar la custodia con más datos | Una etiqueta se puede copiar. El responsable compara foto, modelo y serie, y contrasta el historial de movimientos antes de transferir el equipo. |

## Pruebas ejecutadas

Entorno local aislado con PostgreSQL, Nginx y los cuatro microservicios. Se utilizaron cuentas y equipos de laboratorio. Las comprobaciones del navegador son adicionales a las 27 pruebas de pytest que pasaron con 18 advertencias.

| Prueba | Resultado observado |
|---|---|
| Alta con previsualización y evidencia | Se abrió la etiqueta del equipo nuevo y se recuperó la foto desde el expediente. |
| Dos activos de demostración | ZXing leyó los identificadores PC-001 y NET-004 con su prefijo completo en pantalla, PNG y PDF de una página. |
| Navegación y permisos | El enlace pidió sesión y luego abrió el equipo esperado. Se ocultó la transición de estado al auditor. |
| Formatos y lectura | Se probaron imagen ilegible, permiso denegado, vídeo simulado, liberación de la pista, serie manual, enlace externo y QR inexistente coincidente con una serie. |
| Presentación | Se verificaron escritorio y 390 píxeles de ancho en Chrome. Pasaron tanto la ruta local `/app/` como la raíz HTTPS simulada con las peticiones dirigidas al entorno aislado. |

**Pendiente en AWS y en campo.** Confirmar la versión servida por CloudFront, la lectura con cámara física y el resultado en papel. En la revisión anterior cuatro equipos con acta aún aparecían en seguimiento en el informe. La mejora de etiquetas no modifica los eventos de cierre. Comprobar por separado [CP-14](../notebooklm/08_Pruebas_y_brechas.md) antes de dar por conciliados los informes.

## Repetir la prueba de navegador

Desde la raíz de Git, con Chrome instalado, el [entorno modular de desarrollo](../guias_ejecucion_e_infraestructura/01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md) activo y una cuenta de auditor local. La base de prueba debe conservar los equipos de ejemplo `QR-UIDA-PC-001` y `QR-UIDA-NET-004` y la serie `SN-DELL-9001`.

```powershell
python -m venv .venv-qr
.\.venv-qr\Scripts\python.exe -m pip install -r tests/smoke/requirements-qr.txt
$env:ECO_QR_LOCAL = 'http://127.0.0.1:8080/app/'
.\.venv-qr\Scripts\python.exe tests/smoke/verify_qr.py
```

El programa solicita la cuenta de laboratorio sin guardar la contraseña. El flujo de integración continua crea un auditor temporal en su propia base de desarrollo. Para revisar el resto del proyecto, usa el entorno de pruebas habitual.

```powershell
node --check produccion/frontend/vanilla/app.js
node --check produccion/frontend/vanilla/qr.js
.\.venv\Scripts\python.exe -m ruff check produccion tests
.\.venv\Scripts\python.exe -m pytest -q
```

## Publicación y mantenimiento

La [guía por integrante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md) incluye las rutas que deben invalidarse. Publica el frontend completo con su configuración de entorno. En AWS la raíz de CloudFront y en local `/app/` deben servir los mismos archivos de la versión elegida.

El archivo [qr.js](../../produccion/frontend/vanilla/qr.js) usa [qrcode-generator 2.0.4](https://github.com/kazuhikoarase/qrcode-generator) con licencia MIT y [jsQR 1.4.0](https://github.com/cozmo/jsQR) con licencia Apache 2.0. El paquete local se generó combinando y minificando ambos módulos con esbuild 0.25.12. Los avisos se conservan en [vendor](../../produccion/frontend/vanilla/vendor/). La aplicación se ejecuta sin instalar Node ni consultar un proveedor de códigos.

Para regenerar el paquete, ejecuta en una carpeta temporal vacía fuera del repositorio. Verifica las licencias, copia el resultado a `produccion/frontend/vanilla/vendor/` y repite la prueba de lectura.

```powershell
npm.cmd install --ignore-scripts --save-exact qrcode-generator@2.0.4 jsqr@1.4.0 esbuild@0.25.12
Set-Content eco-entry.js -Encoding ascii -Value "import qrcode from 'qrcode-generator'; import jsQR from 'jsqr'; window.EcoQrCodec={qrcode,jsQR};"
.\node_modules\.bin\esbuild.cmd eco-entry.js --bundle --minify --legal-comments=inline --outfile=qr-codec.min.js
```
