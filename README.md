# EcoRAEE Cloud

Abre **EcoRAEE-App.code-workspace** para trabajar en VS Code. La aplicación y su infraestructura viven en [produccion/](produccion/README.md).

| Carpeta | Uso |
| --- | --- |
| produccion | Frontend estático, cuatro microservicios, Lambda, CloudFormation y ejecución local con Compose |
| versiones_academicas/parte_ii | Backend monolítico, pruebas de la Parte II y PM2 |
| docs | Documentación, decisiones y registro de cambios |
| archivo_academico | Evidencias, bases de datos académicas, matemática, innovación e infraestructura anterior |
| tests | Integración de servicios, pruebas Lambda y comprobaciones HTTP |

Consulta el [registro de migración](docs/historial/MIGRACION_PRODUCCION.md) para las pruebas y los límites de verificación.

Los tres integrantes pueden seguir la [guía de publicación en AWS por estudiante](docs/guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md), con responsabilidades, comandos y comprobaciones para datos, infraestructura y frontend.

Para levantar la versión local de la Parte II con entorno virtual y `fastapi dev`, ejecuta `powershell -ExecutionPolicy Bypass -File .\iniciar_local.ps1` desde la raíz del repositorio en PowerShell. El script instala `versiones_academicas/parte_ii/backend/requirements.txt` y abre la app en `http://127.0.0.1:8000/app/`. Si estás en WSL, ejecuta `exit` antes del comando. El entorno `.venv\Scripts` pertenece a Windows.

Para preparar la defensa, consulta la [guía de arquitectura empresarial](docs/arquitectura_empresarial/GUIA_DEFENSA_ECORAEE.md) y el [glosario del proyecto](docs/arquitectura_empresarial/GLOSARIO_DEFENSA_ECORAEE.md).
