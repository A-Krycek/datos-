# Verificación de Git y entregas de arquitectura en la nube · 10 de diciembre de 2026

El HEAD remoto de [main](https://github.com/A-Krycek/datos-/commit/e6da94371398345de0e12b23dccea034cb024710) corresponde al merge del PR 4. Su árbol incluye Auth, Devices, Evidences y Network, cada uno con Dockerfile, y el gateway Nginx. Coexisten con el monolito. El HEAD de la copia integradora era 445a625 antes de esta revisión; no asumir que sus cambios de trabajo están en GitHub. Ver [cambios de implementación](MEJORAS_AWS_SEGURIDAD_Y_UX.md) y [revisión previa](REVISION_Y_CORRECCIONES_2026-12-10.md).

## Parte I · Lucidchart

| Criterio | Evidencia y límite |
|---|---|
| Arquitectura con iconos oficiales: EC2, VPC, RDS, S3, IAM, comunicaciones, monitoreo y trazabilidad | Hay plantillas y documentación en [infraestructura](infrastructure/aws_cloud/). No se identificó el enlace o archivo Lucidchart en la búsqueda; no se certifican formato, iconos, rutas ni legibilidad. Distinguir EC2 de la evolución posterior a ECS. |
| Organización de identidades | La plantilla de roles del equipo no demuestra usuarios, grupos, pertenencias ni la distinción entre políticas administradas por AWS y políticas administradas por el cliente. Verificar las cinco responsabilidades (infraestructura, BD, aplicación, desarrollo, monitoreo) en el diagrama entregado. |
| Entrega única | Pendiente abrir un único documento con ambos diagramas. Ausencia en la búsqueda no significa que no se entregó. |

## Parte II · Pruebas sin AWS

- 13 pruebas aprobadas, 18 advertencias (14,31 s). Incluyen CRUD, consulta, actualización, baja lógica, RBAC, trazabilidad, integración de servicios y handlers con dobles. No es una prueba de contenedores distribuidos ni de AWS.
- Chrome real, FastAPI en loopback y SQLite temporal; solicitudes del navegador a otros orígenes bloqueadas. Inicio de sesión: HTTP 200. Alta por formulario con fotografía: POST de evidencia 404, seguido de POST del equipo 201. Lectura directa de SQLite: QR-E2E y serie SN-E2E. La limpieza del directorio temporal notificó un bloqueo del archivo SQLite en Windows después de la lectura; no afecta la secuencia HTTP observada.
- **Defecto funcional:** el formulario sube la foto antes de existir el QR; continúa y anuncia éxito total aun cuando falla la foto. El monolito usa S3 para el almacenamiento válido. La Parte II necesita un recorrido exclusivamente local que cree el equipo, asocie y recupere la foto con almacenamiento local y permita reintentar sin duplicar el equipo.
- **Integridad:** el DDL académico de SQL Server incluye claves foráneas, pero no se observaron cláusulas REFERENCES/FOREIGN KEY en el inicializador SQLite del monolito. Activar el pragma de SQLite no crea restricciones. No acreditar este criterio con el DDL de otro motor.
- El CRUD se comprobó por API; el alta y el login también por navegador. No se demostró por navegador todo el ciclo hasta destino final, ni se verificó un reinicio de PostgreSQL o del despliegue Compose.
- **Entrega:** no se localizó un video o enlace identificable en la búsqueda. Duración máxima de cinco minutos, participación individual e integración mostrada: no verificables sin la grabación.
