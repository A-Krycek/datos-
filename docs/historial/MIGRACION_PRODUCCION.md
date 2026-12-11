# Migración a produccion · 11 de diciembre de 2026

## Corrección de caracteres del 11 de diciembre de 2026

Se restauraron las tildes y la letra ñ que habían quedado sustituidas por signos de interrogación en el README principal, el mensaje de inicio de sesión del formulario y las preguntas del comando de alta de administradores. El espacio de VS Code guarda los archivos en UTF-8. La revisión recorrió los archivos de texto versionados y distinguió los parámetros de URL y el informe histórico en UTF-16 de los textos dañados.

La raíz desplegable es [produccion](../../produccion/README.md). La rama local es migracion/produccion-ecoraee.

| Origen | Destino |
| --- | --- |
| frontend/vanilla, microservices y serverless | produccion, con las pruebas en tests |
| Infraestructura AWS activa | produccion/infrastructure/aws |
| backend y ecosystem.config.js | versiones_academicas/parte_ii |
| evidence, database, math e innovation | archivo_academico |
| Configuraciones históricas y simuladores | archivo_academico/infraestructura_historica |
| Bitácoras y README anterior | docs/historial |

Los archivos versionados se movieron con git mv. Se conservaron los archivos locales que aún carecían de seguimiento. Los espacios de VS Code y las rutas de CI apuntan a la nueva estructura.

## Cambios operativos

- Cuatro contenedores FastAPI y un gateway local. El único puerto publicado por Compose corresponde al gateway.
- Inicialización versionada antes del arranque, con bloqueo transaccional en PostgreSQL. Diez relaciones tienen restricciones verificadas. Las referencias históricas sin padre detienen la migración y conservan los datos originales.
- Volumen para las fotografías, selección del centro y lote desde la API y contextos de construcción con .dockerignore. El ejemplo de entorno deja vacías las claves.
- El despliegue AWS prepara una imagen por servicio, ejecuta la migración sobre RDS mediante una tarea puntual de ECS y genera la configuración del frontend en una copia temporal.

## Evidencia de verificación local

- 13 pruebas automatizadas aprobadas. Ruff pasó. La suite presenta avisos de deprecación.
- Copia aislada de produccion en WSL con PostgreSQL 16 y Docker Compose. Se verificó el nombre de cada servicio detrás de las cuatro rutas del gateway.
- Microsoft Edge completó el inicio de sesión y el registro de un equipo. La imagen seleccionada se decodificó en la vista previa y el servidor confirmó su carga.
- Se actualizó el equipo por API, se recrearon el gateway y el servicio de evidencias y se compararon los bytes descargados con el PNG original. Coincidieron. La actualización del equipo persistió.
- Se repitió la migración. En otra base de prueba se introdujo una evidencia huérfana, se confirmó que bloqueaba la migración y seguía presente y, tras retirar el dato sintético, tres migraciones simultáneas concluyeron con las diez claves foráneas validadas.

## Pendientes para AWS

La verificación del ALB activo, RDS, Lambda, IAM y CloudFront requiere una cuenta AWS y un despliegue autorizado. El tramo CloudFront–ALB declarado usa HTTP. La revisión de integridad cubre las relaciones implementadas; la certificación completa de 3FN queda pendiente de contrastar los catálogos de modelo, condición, clasificación y destino con las dependencias funcionales aprobadas por el equipo.
