# BITÁCORA VIVA DE CONTEXTO, DECISIONES Y CAMBIOS — ECORAEE CLOUD

> [!IMPORTANT]
> **Propósito de este documento:** A partir del **5 de diciembre de 2026**, este archivo funciona como el **registro vivo único de contexto** del proyecto. Toda decisión arquitectónica, ajuste de código, corrección de seguridad o cambio documental debe quedar asentado aquí con **fecha, hora, motivo, decisión y archivos modificados**.

---

## Formato Estándar para Nuevas Entradas
```markdown
### [YYYY-MM-DD HH:MM] — Título corto del cambio o decisión
* **Responsable / Solicitante:** ...
* **Contexto / Problema:** ...
* **Decisión / Acción Aplicada:** ...
* **Archivos Afectados:** ...
* **Estado / Verificación:** ...
```

---

## Registro Histórico Consolidado

### [2026-10-19] — Corrección de Modelo Conceptual EER (Retroalimentación Docente BDD)
* **Responsable / Solicitante:** Ing. María del Carmen Salazar Torres (Docente BDD) / Grupo 8
* **Contexto / Problema:** El modelo EER de Fase 1 omitía el discriminador (clave parcial) en la entidad débil `DETALLE_MOVIMIENTO` y el PDF contenía términos comerciales ajenos ("clientes, facturas, pedidos").
* **Decisión / Acción Aplicada:** Se incorporó la clave parcial `numero_linea` (y clave compuesta `(id_movimiento, numero_linea)` en el modelo relacional/físico) y se reemplazó la sección de dominios por los 4 dominios propios de economía circular RAEE.
* **Archivos Afectados:** `docs/memoria_tecnica/RETROALIMENTACION_DOCENTE_BDD_19_OCT.md`, scripts DDL Fase 2 y Fase 3.
* **Estado / Verificación:** Corregido y mantenido compatible en entregas posteriores.

### [2026-10-28 al 2026-11-01] — Consolidación Fase 2 BDD y Entrega AEI-02 TO-BE
* **Responsable / Solicitante:** Grupo 8 (Pazmiño, Herrera, Llamuca)
* **Contexto / Problema:** Articular arquitectura empresarial TO-BE con el esquema relacional y el algoritmo matemático.
* **Decisión / Acción Aplicada:** Creación de entregable `AEI-02` con diagramas `D1` a `D6` en triple formato (`.bpmn`, `.mmd`, `.png`) y formalización del modelo de red logística con Edmonds-Karp.
* **Archivos Afectados:** `docs/arquitectura_empresarial/`, `database/sql_server/fase2/`, `math/`.
* **Estado / Verificación:** Integrado en commits `2fcbecb` y `fb99f0f`.

### [2026-11-23] — Motor Dual Nativo, Plan de Mejora REST, Fusión Frontend y Despliegue PM2 en EC2
* **Responsable / Solicitante:** Ihair Llamuca (`A-Krycek`) & Daniel Pazmiño (`danixdy8`)
* **Contexto / Problema:** SQLAlchemy fallaba con `lastrowid` en PostgreSQL RDS; faltaban endpoints REST completos (`GET /id/{id}`, paginación, `PATCH`, baja lógica); rutas con `\r` rompían Git en Windows; `styles.css` bloqueaba el scroll vertical; Uvicorn corría manualmente en EC2 sin reinicio automático.
* **Decisión / Acción Aplicada:**
  1. Eliminación de SQLAlchemy por `AdaptableCursor`/`AdaptableConnection` (`sqlite3` + `psycopg2`).
  2. Saneamiento del índice Git (`2a1622b`).
  3. Implementación de mejoras REST y suite de 16 pruebas (`995ff47`).
  4. Fusión respetuosa con `danixdy8/Cambios_frontend` conservando foto obligatoria S3, `<datalist>` y detector Mixed Content junto al scroll fluido UIDE (`509031e`, `5e76442`).
  5. Migración de Uvicorn en EC2 (`ip-172-31-12-142`) a **PM2** con `pm2 save` y `pm2 startup` (`13ccfaa`).
* **Archivos Afectados:** `backend/app/`, `frontend/vanilla/`, `infrastructure/aws_cloud/03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`.
* **Estado / Verificación:** 16/16 pruebas aprobadas y servicio corriendo bajo PM2.

### [2026-11-29] — Purga de Proyectos Ajenos y Reestructuración Internacional
* **Responsable / Solicitante:** Ihair Llamuca
* **Contexto / Problema:** El directorio de avances mezclaba trabajos no relacionados con EcoRAEE (maestría, app móvil Expo, soporte USB, Hidrógeno Verde).
* **Decisión / Acción Aplicada:** Extracción limpia a `ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE/`, adopción de las 8 carpetas del Apéndice B del syllabus, creación de `ADR-001` a `ADR-005`, `.github/workflows/ci.yml`, `DOCUMENTACION_GENERAL_ECORAEE_MASTER.md` y reorganización del repositorio GitHub (`4d7f6bd`).
* **Archivos Afectados:** Toda la estructura de `ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE/`.
* **Estado / Verificación:** Completado y auditado.

### [2026-12-03 09:20–12:36] — Guías por Asignatura, Banco de Preguntas TOGAF/Sílabo y Endurecimiento de Auditoría
* **Responsable / Solicitante:** Ihair Llamuca + Auditoría Técnica (`AUDITORIA_CAMBIOS_NECESARIOS_ECORAEE.md`)
* **Contexto / Problema:** Necesidad de documentación de defensa por cada materia y detección de brechas de seguridad/coherencia (secretos en código, bypass demo en `auth.py`, S3 sin RBAC/validación, discrepancia 51 vs 10 tablas, HTTP/puerto 8000 abierto).
* **Decisión / Acción Aplicada:**
  1. Creación de `HISTORIAL_CAMBIOS_Y_ERRORES.md`, 5 guías por materia en `docs/documentacion_por_materia/` y banco extendido de 27 preguntas/dilemas del sílabo de Arquitectura Empresarial (`01B_BANCO_PREGUNTAS_ARQUITECTURA_SILABO_COMPLETO.md`).
  2. Aplicación de endurecimiento técnico: eliminación de secretos y bypass demo en backend/frontend; hashing con `bcrypt` (Passlib); creación de `backend/scripts/seed_dev.py`; tabla `evidencia` + validación MIME/tamaño/UUID + RBAC en `evidences.py`; `CORS_ORIGINS` explícito; `PRAGMA foreign_keys = ON`; `lifespan` de FastAPI; `frontend/vanilla/config.js`; `MATRIZ_CORRESPONDENCIA_DATOS.md`; `04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf` para HTTPS cerrando puerto 8000 público; migración a `pytest` + `pyproject.toml` (`ruff`).
* **Archivos Afectados:** `backend/`, `frontend/vanilla/`, `infrastructure/aws_cloud/`, `docs/`, `HISTORIAL_CAMBIOS_Y_ERRORES.md`, `DOCUMENTACION_GENERAL_ECORAEE_MASTER.md`.
* **Estado / Verificación:** Documentado y verificado.

### [2026-12-05 22:46] — Renombrado de Guías de Ejecución, Seccionado de Lectura, Responsabilidades de Grupo y Paquete NotebookLM
* **Responsable / Solicitante:** Ihair Llamuca
* **Contexto / Problema:** Los instructivos de ejecución (local, AWS, SQL Server) estaban dispersos y con nombres poco descriptivos; el equipo necesitaba un paquete ordenado por secciones listo para cargar en NotebookLM, un archivo explícito con las responsabilidades reales de cada integrante (Grupo 8) y esta bitácora continua.
* **Decisión / Acción Aplicada:**
  1. Renombrado descriptivo de los archivos en `infrastructure/aws_cloud/` (`01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md`, `02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`, `03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`, `04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`).
  2. Creación de carpeta seccionada `docs/guias_ejecucion_e_infraestructura/` (`00_INDICE_EJECUCION_Y_LECTURA.md`, `01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md`, `02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md`, `03_COMO_EJECUTAR_BASE_DE_DATOS_SQL_SERVER_Y_PRUEBAS.md`).
  3. Creación de `docs/equipo_y_contexto/RESPONSABILIDADES_POR_INTEGRANTE_GRUPO_8.md` detallando el aporte exacto de Ihair Llamuca (`A-Krycek`), Daniel Pazmiño (`danixdy8`) y Matias Herrera.
  4. Creación de esta bitácora viva `BITACORA_CONTEXTO_Y_DECISIONES.md`.
  5. Generación de la copia completa y seccionada para NotebookLM en `NOTEBOOKLM_ECORAEE_SECCIONADO/`.
* **Archivos Afectados:** `infrastructure/aws_cloud/`, `docs/guias_ejecucion_e_infraestructura/`, `docs/equipo_y_contexto/`, `BITACORA_CONTEXTO_Y_DECISIONES.md`, `README.md`, `DOCUMENTACION_GENERAL_ECORAEE_MASTER.md`, y carpeta externa `NOTEBOOKLM_ECORAEE_SECCIONADO/`.
* **Estado / Verificación:** Completado con 0 enlaces rotos detectados.

### [2026-12-05 23:09] — Creación del Compendio Total Unificado para Prueba Interactiva (`github.io`)
* **Responsable / Solicitante:** Ihair Llamuca
* **Contexto / Problema:** El usuario requiere un único archivo Markdown condensado con todo el proyecto para generar una plataforma de pruebas interactivas en GitHub Pages (`github.io`), evaluando si conviene hacer una sola prueba o dividirla por partes.
* **Decisión / Acción Aplicada:**
  1. Se redactó `ECORAEE_COMPENDIO_TOTAL_PARA_PRUEBA_GITHUB_IO.md` organizado internamente en 8 bloques modulares (Módulos 0 a 7: Equipo/Reglas, Arquitectura Empresarial, Matemática Discreta, Bases de Datos, AWS/Seguridad/Downtime, Innovación Social, Errores/Pruebas y Especificación de Quizzes).
  2. Se recomendó el enfoque **Híbrido Modular (1 sola web SPA en `github.io` con selector de 6 evaluaciones por materia/tema + Simulador Final Integrado)** para maximizar profundidad sin saturar al estudiante.
  3. Se sincronizó una copia en `NOTEBOOKLM_ECORAEE_SECCIONADO/00_INICIO_Y_RESPONSABILIDADES/`.
* **Archivos Afectados:** `ECORAEE_COMPENDIO_TOTAL_PARA_PRUEBA_GITHUB_IO.md`, `BITACORA_CONTEXTO_Y_DECISIONES.md`, `NOTEBOOKLM_ECORAEE_SECCIONADO/00_INICIO_Y_RESPONSABILIDADES/`.
* **Estado / Verificación:** Completado y sincronizado.

### [2026-12-10 09:05] — Integración de Parte III AWS (Microservicios + Serverless PR #4), Orden Resumida y Avance Roadmap AEI-03
* **Responsable / Solicitante:** Ihair Llamuca + Compañeros (`sethbis` / `A-Krycek/datos-` PR #4 `e6da943`)
* **Contexto / Problema:** El equipo fusionó en GitHub la evolución arquitectónica **Parte III** (4 microservicios Docker en ECS Fargate + ALB + 3 Lambdas + API Gateway + SQS/DLQ + SNS + DynamoDB). Además se debía guardar la esencia de la nueva orden oficial, actualizar la carpeta local sin borrar avances previos ni archivos renombrados, e incorporar el entregable **AEI-03 Semana 16 (Roadmap y Gobierno ARB)** elaborado el 9 de diciembre.
* **Decisión / Acción Aplicada:**
  1. Se sincronizó el clon Git local (`PROYECTO_ECORAEE_CLOUD_COMPLETO_EQUIPO`) haciendo fast-forward a `origin/main` (`e6da943`).
  2. Se redactó `docs/memoria_tecnica/ORDEN_PARTE_III_MICROSERVICIOS_SERVERLESS_AWS.md` con la esencia completa de la asignación Parte III (Lucidchart, Alternativas A/B/Híbrida, Seguridad/CloudWatch y Video de 10 min).
  3. Se integraron en `ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE/` todos los directorios y archivos de Parte III (`microservices/`, `serverless/`, `docker-compose.yml`, `CAMBIOS_PARTE_3_AWS.md`, `docs/arquitectura_cloud_parte3/`, `infrastructure/aws_cloud/04_cloudformation_microservices_ecs.yaml`, `ecs/`, `scripts/`, `infrastructure/ci/ecoraee_ci.yml`, `frontend/vanilla/app.js` + `config.js`) **preservando íntegramente** nuestras guías por materia, guías seccionadas, responsabilidades de grupo, compendio `github.io` y archivos renombrados en `infrastructure/aws_cloud/`.
  4. Se integró la carpeta `docs/arquitectura_empresarial/AEI-03_Semana16_EcoRAEE/` con `Grupo_8_Pazmino_Herrera_Llamuca_AEI03_Semana16_EcoRAEE.docx`, `D1_Roadmap_Transformacion_EcoRAEE` (`.mmd`/`.png`) y `D2_Gobierno_ARB_Cambios_EcoRAEE` (`.mmd`/`.png`).
  5. Se actualizó el paquete `NOTEBOOKLM_ECORAEE_SECCIONADO/` con los nuevos insumos de Parte III y AEI-03.
* **Archivos Afectados:** `microservices/`, `serverless/`, `docs/arquitectura_cloud_parte3/`, `docs/arquitectura_empresarial/AEI-03_Semana16_EcoRAEE/`, `docs/memoria_tecnica/ORDEN_PARTE_III_MICROSERVICIOS_SERVERLESS_AWS.md`, `infrastructure/aws_cloud/`, `frontend/vanilla/`, `README.md`, `DOCUMENTACION_GENERAL_ECORAEE_MASTER.md`, `BITACORA_CONTEXTO_Y_DECISIONES.md` y `NOTEBOOKLM_ECORAEE_SECCIONADO/`.
* **Estado / Verificación:** Integrado y validado con comprobación de enlaces relativos.
