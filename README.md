# EcoRAEE Cloud

[Estudiar para la defensa](docs/notebooklm/00_Empezar_aqui.md) · [31 fuentes para NotebookLM](docs/notebooklm/INDICE_DE_FUENTES.md) · [Estado modular v005, reglas y pruebas](docs/ESTADO_MODULAR.md) · [Arranque local](docs/guias_ejecucion_e_infraestructura/01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md)

Abre **EcoRAEE-App.code-workspace** para trabajar en VS Code. La aplicación y su infraestructura viven en [produccion/](produccion/README.md).

**Etiquetas de equipos.** Abre **Catálogo de Dispositivos → Detalle y QR** para descargar el PNG o imprimir. En **Trazabilidad Ininterrumpida → Escanear QR** elige cámara o foto. Para ensayar con dos dispositivos genera la etiqueta desde el dominio publicado. [Ver instrucciones, pruebas y límites](docs/historial/ETIQUETAS_QR.md).

| Carpeta | Uso |
| --- | --- |
| produccion | Frontend estático, cuatro microservicios, Lambda, CloudFormation y ejecución local con Compose |
| versiones_academicas/parte_ii | Backend monolítico, pruebas de la Parte II y PM2 |
| docs | Documentación, decisiones y registro de cambios |
| archivo_academico | Evidencias, bases de datos académicas, matemática, innovación e infraestructura anterior |
| tests | Integración de servicios, pruebas Lambda, HTTP y lectura de etiquetas |

Consulta el [registro de migración](docs/historial/MIGRACION_PRODUCCION.md) para las pruebas y los límites de verificación.

Para implementar EcoRAEE en AWS, empieza por la [guía general de despliegue](docs/guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md) y consulta la [guía por integrante](docs/guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md) para accesos, datos, frontend y evidencias.

Para levantar la versión local de la Parte II con entorno virtual y `fastapi dev`, ejecuta `powershell -ExecutionPolicy Bypass -File .\iniciar_local.ps1` desde la raíz del repositorio en PowerShell. El script instala `versiones_academicas/parte_ii/backend/requirements.txt` y abre la app en `http://127.0.0.1:8000/app/`. Si estás en WSL, ejecuta `exit` antes del comando. El entorno `.venv\Scripts` pertenece a Windows.

Para preparar la defensa, consulta la [guía de arquitectura empresarial](docs/arquitectura_empresarial/GUIA_DEFENSA_ECORAEE.md) y el [glosario del proyecto](docs/arquitectura_empresarial/GLOSARIO_DEFENSA_ECORAEE.md).
