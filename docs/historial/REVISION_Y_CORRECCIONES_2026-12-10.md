# EcoRAEE | Revisión y correcciones del 10 de diciembre de 2026

Referencia: [consigna de quinto semestre](docs/Proyecto_Integrador_Quinto_Semestre.pdf), secciones 9–11 y apéndice B. Se trabajó en la copia integradora sin eliminar archivos, sustituir entregas históricas ni confirmar los cambios previos del equipo en Git.

| Antes | Corrección aplicada | Cómo comprobarla |
|---|---|---|
| El inicio rápido mezclaba rutas de la raíz y del backend. | El [README](README.md) usa la raíz tanto para iniciar FastAPI como para lanzar las pruebas. | Seguir el inicio rápido desde la carpeta integradora. |
| Pytest y GitHub Actions omitían las suites de la Parte III. | [Configuración](pyproject.toml) y [workflow activo](.github/workflows/ci.yml) cubren las tres suites; CI también valida Compose y construye las imágenes. | Desde la raíz: python -m pytest -q. |
| La guía del equipo conservaba dos nombres de infraestructura obsoletos. | Se actualizaron las rutas en las [instrucciones](docs/memoria_tecnica/LEAME_INSTRUCCIONES_EQUIPO.txt). | Abrir ambos destinos en infrastructure/aws_cloud. |
| PostgreSQL y cuatro servicios publicaban puertos en todas las interfaces. | [Compose](docker-compose.yml) conserva los puertos de depuración en loopback; el gateway sigue en 8080. | docker compose config --quiet. |
| API Gateway admitía cualquier origen de navegador. | [SAM](serverless/template.yaml) comparte FrontendOrigin con las funciones HTTP. Al desplegar, indicar el origen real del frontend. | Verificar en el entorno desplegado. CORS no reemplaza autorización. |

**Pruebas locales:** Python 3.12, dependencias en entorno temporal, Ruff sin hallazgos; 13 pruebas aprobadas en 13 s, con 18 advertencias. Los casos CP-01 a CP-16 se agrupan en una prueba: no son 16 funciones pytest independientes. Las pruebas con dobles de AWS no demuestran un despliegue real.

## Preparación para la entrega

| Área de la consigna | Evidencia localizada | Qué contrastar antes de presentar |
|---|---|---|
| Matemáticas | [Formalización, demostración y red de Quito](math/) | Seguir un dato del sistema hasta el cálculo e interpretar el resultado. Conservar también la corrección docente original. |
| Datos | [Modelos y scripts de fases 2 y 3](database/) | Ejecutar en SQL Server; adjuntar planes antes/después, concurrencia, rollback y recuperación. Distinguir el modelo académico del esquema del MVP. |
| Nube | [Infraestructura](infrastructure/) y [funciones](serverless/) | Mostrar despliegue, IAM, métricas, alarma, costos y recuperación. No se crearon recursos en AWS. |
| Innovación | [Análisis social y pitch en inglés](innovation/) | Vincular una decisión concreta de diseño con el actor afectado y mostrarla en la demo. |
| Arquitectura empresarial | [AS-IS, TO-BE y gobierno](docs/arquitectura_empresarial/) | Trazar una brecha hasta su acción en el roadmap, responsable y métrica. |
| Integración | [Memoria](DOCUMENTACION_GENERAL_ECORAEE_MASTER.md) y [evidencias](evidence/) | Para el mismo QR, demostrar ingreso, cambios de estado, evidencia y destino final; asociar requisito, prueba, resultado y captura. |

La presencia de un archivo no acredita por sí sola el criterio. Este registro complementa, no reemplaza, las entregas y observaciones originales. No se verificaron en vivo AWS, SQL Server ni el recorrido completo de navegador.
