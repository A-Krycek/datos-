# HISTORIAL GENERAL DE CAMBIOS, ERRORES DETECTADOS Y SOLUCIONES — ECORAEE CLOUD

**Proyecto:** EcoRAEE Cloud — Plataforma Cloud para la Gestión, Trazabilidad y Optimización de Residuos Electrónicos en un Ecosistema de Economía Circular  
**Institución:** Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)  
**Semestre:** Quinto Semestre — Período Académico 2026  
**Última actualización:** Diciembre 2026  

---

## 1. Propósito del Documento

Este documento consolida la **trazabilidad histórica completa** de la evolución técnica y académica de **EcoRAEE Cloud**. Registra de forma transparente:
1. Cada cambio estructural, funcional y de infraestructura aplicado a lo largo del desarrollo.
2. **Todos los errores, bloqueos técnicos, conflictos de integración y observaciones docentes** encontrados durante el desarrollo, pruebas y despliegue en AWS.
3. La causa raíz diagnosticada y la solución técnica exacta aplicada para remediar cada fallo.

---

## 2. Línea de Tiempo e Historial de Cambios (Control de Versiones)

| Fase / Hito | Commit(s) Clave | Descripción del Cambio Aplicado | Impacto en el Sistema |
| :--- | :---: | :--- | :--- |
| **Fase 1: Diagnóstico y EER Inicial** | Base inicial | Levantamiento de arquitectura empresarial AS-IS (`Fase 1 - Diagnostico y Arquitectura Empresarial AS-IS.pdf`) y diseño conceptual EER inicial en notación Chen. | Estableció la línea base de procesos y las entidades iniciales del campus UIDA. |
| **Corrección Docente BDD (19 Oct)** | Documentado | Recepción de retroalimentación de la Ing. María del Carmen Salazar Torres sobre entidad débil `DETALLE_MOVIMIENTO` y terminología del dominio RAEE. | Alineación conceptual del EER con el dominio de economía circular y depuración de términos comerciales. |
| **Fase 2: SQL Server & AEI-02 TO-BE** | `2fcbecb`, `fb99f0f` | Consolidación de scripts DDL/DML/pruebas/consultas en SQL Server (`01_DDL.sql` a `04_consultas.sql`), entrega AEI-02 Arquitectura Empresarial TO-BE y diagramas `D1`–`D6` (`.bpmn`, `.mmd`, `.png`). | Estandarizó las 30 tablas nucleares y definió las vistas de negocio, datos, aplicaciones y tecnología. |
| **Migración UI y Desbloqueo Inicial** | `322f2a0`, `32e42ec`, `f3a7289`, `c4a702` | Eliminación de emojis por iconografía corporativa, implementación de perfil RBAC de mínimo privilegio, primera migración de interfaz a React/Vite y corrección inicial de flexbox. | Profesionalización de la interfaz y control de accesos por rol (`CP-01`). |
| **Fallback SQLite e Integración S3** | `56b788f`, `0d3bde4`, `e1aba2c` | Incorporación de fallback automático a SQLite local, creación del router `evidences.py` para carga a Amazon S3 con Presigned URLs e integración de Fase 3 SQL Server (Grupo 8: vistas, SPs, triggers y transacciones ACID). | Permitió ejecutar el prototipo sin depender de PostgreSQL local y cumplió los objetivos de Fase 3 BDD. |
| **Eliminación de SQLAlchemy y Motor Dual** | `58356ef`, `0a03a03`, `ac8b170` | Refactorización de `backend/app/database.py` para operar de forma nativa con `sqlite3` y `psycopg2` mediante `AdaptableConnection` y `AdaptableCursor`, corrigiendo compatibilidad de `lastrowid` / `RETURNING` en RDS. | Eliminó fricciones entre motores SQLite (dev) y PostgreSQL RDS (prod). |
| **Branding UIDE y Montaje SPA Vanilla** | `acd5c7a`, `1e0ebd9`, `d1d780e` | Adopción de SPA Vanilla cero-build en `frontend/vanilla/` montada en `/app`, aplicación de colores institucionales UIDE (`#920049` Vino Tinto, `#E8A701` Oro, `#240012` Vino Oscuro) y resolución dinámica de `API_BASE_URL`. | Redujo tiempos de carga y permitió despliegue directo tanto en S3 como en EC2 (`/app`). |
| **Saneamiento de Árbol Git en Windows** | `afc173c`, `2a1622b` | Eliminación de rutas corruptas que contenían caracteres de retorno de carro (`\r`) al final del nombre. | Desbloqueó `git pull`, `git checkout` y `git read-tree` en sistemas Windows NTFS. |
| **Desbloqueo Fluido de Scroll y Evidencias** | `00a566d`, `ff48ced`, `72a3956`, `9f7a677` | Desbloqueo de `overflow-y: auto` en `styles.css`, incorporación de foto obligatoria en registro de dispositivos para S3, `<datalist>` de categorías/modelos y detección automática de Contenido Mixto (`HTTPS` -> `HTTP`). | Usabilidad completa en todas las resoluciones, prevención de registros sin evidencia física y diagnóstico instantáneo de red en navegador. |
| **Plan de Mejora API REST (16 Pruebas)** | `995ff47` | Implementación de consulta por ID numérico (`/devices/id/{id}`), paginación opcional con metadatos (`?paginated=true`), cabecera `Location` en `POST` (201), actualización parcial `PATCH`, baja lógica (`activo = 0`, estado 8) y suite `test_api_plan.py`. | Cumplimiento estricto de estándares REST y aprobación al 100% de 16/16 pruebas automatizadas. |
| **Fusión Respetuosa de Ramas Equipo** | `509031e`, `5e76442` | Merge de `danixdy8/Cambios_frontend` conservando la lógica de evidencias S3, placeholders y Mixed Content del compañero junto con el scroll fluido UIDE, estilos `.evidence-card` y mejoras REST. | Trabajo colaborativo unificado sin pérdida de aportes de ningún integrante. |
| **Despliegue Producción EC2 con PM2** | `13ccfaa` | Migración de `uvicorn` manual en EC2 (`ip-172-31-12-142`) hacia gestor de procesos **PM2** con persistencia ante reinicios (`pm2 save`, `pm2 startup`) y documentación oficial en `03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`. | Alta disponibilidad operativa, monitoreo de logs y despliegue ágil con `pm2 restart ecoraee`. |
| **Purga y Estándar Internacional** | `4d7f6bd` | Purga de archivos ajenos al escenario EcoRAEE (proyectos de maestría, app móvil Expo, soporte USB, Hidrógeno Verde) y reorganización en 8 directorios estándar + ADRs + CI/CD (`.github/workflows/ci.yml`). | Repositorio auditado, limpio y alineado al Apéndice B y Sección 8.2 del Proyecto Integrador. |

---

## 3. Catálogo Completo de Errores Encontrados y Soluciones Aplicadas

A continuación se documentan los **13 fallos reales** detectados durante el desarrollo, pruebas locales, integración colaborativa y despliegue en AWS, junto con su solución verificada:

### Error 01: Bloqueo de Git en Windows por nombres de archivo con retorno de carro (`\r`)
* **Síntoma / Error Observado:**  
  Al ejecutar `git read-tree`, `git checkout` o `git pull` en Windows, Git fallaba con:  
  `error: invalid path '05_PROTOTIPO_SOFTWARE_ECORAEE/frontend/src/components/layout/Header.jsx\r'` (y lo mismo para `styles.css\r`, `vanilla/index.html\r`, `vanilla/styles.css\r`).
* **Causa Raíz:**  
  Un commit previo creado desde un entorno distinto introdujo entradas en el índice de Git con un carácter invisible `\r` (CR) al final del nombre, lo cual es ilegal en el sistema de archivos NTFS de Windows (`core.protectNTFS`).
* **Solución Aplicada (Commits `afc173c` y `2a1622b`):**  
  Se purgó el índice utilizando `git -c core.protectNTFS=false update-index --force-remove` sobre los 4 archivos corruptos y se reconstruyó el árbol Git limpio.

### Error 02: Viewport bloqueado sin desplazamiento vertical (Scroll roto en Frontend)
* **Síntoma / Error Observado:**  
  En el panel principal y vistas con tablas largas o formularios, la barra de desplazamiento no bajaba o cortaba el contenido inferior.
* **Causa Raíz:**  
  En `styles.css`, los selectores `html, body` y `.app-layout` tenían reglas restrictivas (`height: 100vh; max-height: 100vh; overflow: hidden;`), atrapando el scroll dentro de contenedores flexbox sin altura colapsable correcta en varias resoluciones.
* **Solución Aplicada (Commits `00a566d` y `509031e`):**  
  Se eliminó `max-height: 100vh` y `overflow: hidden` en `body`, estableciendo `overflow-x: hidden; overflow-y: auto; scroll-behavior: smooth; min-height: 100vh;`. Se convirtió `.app-header` y `.sidebar` a `position: sticky` (con `height: calc(100vh - 65px)` solo para el menú lateral), dejando que `.main-content` fluya libremente en toda la página.

### Error 03: Bloqueo de Contenido Mixto (Mixed Content) entre S3 (HTTPS) y EC2 (HTTP)
* **Síntoma / Error Observado:**  
  Al abrir el frontend alojado en Amazon S3 mediante URL `https://`, el navegador mostraba estado desconectado ("Modo Local") aunque la API en EC2 (`http://32.200.238.44:8000`) estuviera activa y respondiendo.
* **Causa Raíz:**  
  Los navegadores modernos bloquean por política de seguridad (*Mixed Content Policy*) cualquier petición `fetch()` hacia un origen `http://` cuando la página anfitriona fue cargada sobre `https://`.
* **Solución Aplicada (Commit `9f7a677`):**  
  Se agregó en `app.js` dentro de `ApiService.checkHealth()` la detección explícita `window.location.protocol === "https:" && API_BASE_URL.startsWith("http://")`. Cuando ocurre, el badge cambia a estado de advertencia (`"HTTPS bloquea HTTP (Usa S3 Website)"`) y permite redirigir con un clic al endpoint HTTP oficial de S3 Website (`http://ecoraee-frontend-uide.s3-website.us-east-2.amazonaws.com`). Además, la API quedó accesible directamente desde `/app` en el mismo origen de EC2.

### Error 04: Fallo de `lastrowid` en PostgreSQL RDS e incompatibilidad de SQLAlchemy
* **Síntoma / Error Observado:**  
  Al registrar dispositivos contra la base de datos en AWS RDS PostgreSQL, el backend no recuperaba correctamente el ID recién insertado (`lastrowid` devolvía `None` o fallaba la sesión ORM al mezclar entornos SQLite/PostgreSQL).
* **Causa Raíz:**  
  SQLite expone `cursor.lastrowid` automáticamente tras un `INSERT`, mientras que PostgreSQL (`psycopg2`) requiere cláusula explícita `RETURNING id_dispositivo` o consulta a secuencia, además de usar marcadores `%s` en lugar de `?` y `NOW()` en lugar de `datetime('now')`.
* **Solución Aplicada (Commits `58356ef`, `0a03a03` y `ac8b170`):**  
  Se eliminó la dependencia rígida de SQLAlchemy y se diseñó `AdaptableCursor` y `AdaptableConnection` en `backend/app/database.py`, traduciendo placeholders `? -> %s` y funciones temporales en tiempo de ejecución, usando `RETURNING` cuando `is_postgres()` es verdadero y `cursor.lastrowid` en SQLite.

### Error 05: `ModuleNotFoundError: No module named 'jose'` en validación JWT
* **Síntoma / Error Observado:**  
  Al ejecutar la suite de pruebas `test_api_plan.py` en entornos Python que tenían instalado `PyJWT` en lugar de `python-jose`, la aplicación fallaba al iniciar con `ModuleNotFoundError: No module named 'jose'`.
* **Causa Raíz:**  
  `backend/app/security.py` importaba únicamente `from jose import JWTError, jwt` sin tolerancia a la librería estándar `PyJWT`.
* **Solución Aplicada (Commit `995ff47`):**  
  Se implementó un bloque de compatibilidad dual en `security.py`:
  ```python
  try:
      from jose import JWTError, jwt
  except ImportError:
      import jwt
      from jwt import PyJWTError as JWTError
  ```

### Error 06: `sqlite3.ProgrammingError: Incorrect number of bindings supplied` en Baja Lógica
* **Síntoma / Error Observado:**  
  Durante la prueba 14 (`DELETE /api/v1/devices/{identifier}`), SQLite arrojó `ProgrammingError` al insertar el evento de baja lógica en `historial_estado`.
* **Causa Raíz:**  
  En `backend/app/routers/devices.py`, la consulta SQL `INSERT INTO historial_estado` tenía 3 marcadores de posición `(?, ?, 8, ?, datetime('now'), ...)`, pero la tupla de parámetros solo enviaba 2 valores `(disp_id, current_user["user_id"])`, omitiendo la secuencia correlativa `seq`.
* **Solución Aplicada (Commit `995ff47`):**  
  Se calculó `seq = MAX(numero_secuencia) + 1` y se pasó explícitamente la tupla completa `(disp_id, seq, current_user["user_id"])`.

### Error 07: `ModuleNotFoundError: No module named 'backend'` al ejecutar `test_api_plan.py` dentro de `backend/tests/`
* **Síntoma / Error Observado:**  
  Al reubicar las pruebas en `backend/tests/test_api_plan.py` según la estructura estándar internacional y ejecutar `python tests/test_api_plan.py` desde `backend/`, Python lanzaba `ModuleNotFoundError: No module named 'backend'`.
* **Causa Raíz:**  
  El script solo agregaba `backend/` a `sys.path`, pero las importaciones internas usaban `from backend.app.main import app`, requiriendo que el directorio padre raíz también estuviera en `sys.path` (o soportar importación relativa a `app.main`).
* **Solución Aplicada:**  
  Se actualizó la resolución de rutas en `backend/tests/test_api_plan.py` agregando tanto `backend_root` como `backend_root.parent` a `sys.path` con fallback `try: from app.main import app except ImportError: from backend.app.main import app`, logrando 16/16 pruebas `[PASS]`.

### Error 08: `AccessDenied` al intentar subir el frontend a Amazon S3 por consola/SDK local
* **Síntoma / Error Observado:**  
  Al intentar automatizar la carga de archivos estáticos al bucket `ecoraee-frontend-uide` en `us-east-2` mediante `boto3`, AWS respondió `botocore.errorfactory.AccessDenied` en `PutObject`.
* **Causa Raíz:**  
  Las credenciales IAM locales pertenecen a la cuenta AWS `895587012049` (usuario `IA`), mientras que el bucket `ecoraee-frontend-uide` y la instancia EC2 `i-0b8f1d79b041051b7` pertenecen a la cuenta AWS de un compañero de equipo sin política de bucket *cross-account* habilitada.
* **Solución Aplicada:**  
  Se dejó empaquetada la carpeta `frontend/vanilla/` lista para carga directa desde la consola propietaria del bucket S3, y simultáneamente se mantuvo montada la SPA dentro del propio backend FastAPI en `/app` (`http://32.200.238.44:8000/app`), evitando dependencias bloqueantes de despliegue.

### Error 09: Servicio `ecoraee.service` inexistente en EC2 y caída de proceso manual `uvicorn`
* **Síntoma / Error Observado:**  
  En la instancia EC2 Ubuntu (`ip-172-31-12-142` / `32.200.238.44`), al intentar reiniciar con `sudo systemctl restart ecoraee`, el sistema indicó que la unidad `ecoraee.service` no existía.
* **Causa Raíz:**  
  El servidor ASGI `uvicorn` había sido lanzado manualmente desde terminal dentro del `venv` (PID inicial `5182`), sin un gestor de demonios ni reinicio automático ante fallos o reinicios del servidor.
* **Solución Aplicada (Reporte del 23 Nov - Commit `13ccfaa`):**  
  Se inspeccionaron procesos (`ps aux`), se liberó el puerto 8000 (`kill`), se instaló Node.js + npm + **PM2** globalmente, y se levantó el servicio bajo PM2 apuntando al binario del entorno virtual (`pm2 start ./venv/bin/uvicorn --name "ecoraee" -- app.main:app --host 0.0.0.0 --port 8000`), activando persistencia con `pm2 save` y `pm2 startup`.

### Error 10: Observaciones Docentes en Modelo EER y Terminología Ajena al Dominio (19 de Octubre)
* **Síntoma / Error Observado:**  
  La docente de Bases de Datos señaló dos defectos que redujeron la nota de Fase 1:
  1. La entidad débil `DETALLE_MOVIMIENTO` carecía de clave parcial (discriminador con subrayado discontinuo en Chen).
  2. La sección "Dominios de Datos" del PDF mencionaba términos comerciales ajenos ("clientes, productos, precios, facturas, pedidos").
* **Causa Raíz:**  
  Omisión gráfica del atributo discriminador en Draw.io y reutilización de texto descriptivo de plantilla genérica de comercio.
* **Solución Aplicada:**  
  Se documentó la corrección en `RETROALIMENTACION_DOCENTE_BDD_19_OCT.md`, se incorporó el discriminador `numero_linea` / clave compuesta `(id_movimiento, id_dispositivo)` en el modelo lógico/físico DDL, y se reescribieron los 4 dominios reales del ecosistema RAEE.

### Error 11: Conflictos de Fusión (`git merge`) entre `main` y `danixdy8/Cambios_frontend`
* **Síntoma / Error Observado:**  
  Al integrar el commit `9f7a677` del compañero (`danixdy8`), surgieron conflictos directos en `styles.css` y `app.js`: su rama introducía lógica clave de subida obligatoria a S3 y detección de Mixed Content, pero accidentalmente reintroducía reglas de `overflow: hidden` que rompían el scroll.
* **Causa Raíz:**  
  Edición concurrente en los mismos archivos desde ramas divergentes.
* **Solución Aplicada (Commits `509031e` y `5e76442`):**  
  Resolución manual cuidadosa conservando **el 100% de las validaciones S3, placeholders `<datalist>`, clases `.evidence-card`/`.evidence-grid` y alerta de Mixed Content** del compañero, combinadas con nuestro scroll fluido UIDE, JWT automático y endpoints REST enriquecidos.

### Error 12: Carencia de estándares REST completos y borrado físico destructivo en API inicial
* **Síntoma / Error Observado:**  
  Los endpoints iniciales de `devices.py` no permitían consultar por ID numérico primario, devolvían arreglos sin metadatos de paginación, carecían de cabecera `Location` al crear (201), no soportaban actualizaciones parciales `PATCH` y ejecutaban borrado destructivo o incompleto.
* **Causa Raíz:**  
  Implementación inicial rápida enfocada solo en flujo feliz básico del frontend.
* **Solución Aplicada (Commit `995ff47`):**  
  Implementación integral del Plan de Mejora API REST (`GET /devices/id/{id}`, `GET /devices?paginated=true`, filtros multicriterio, `Location` header, `PATCH` validado con 422 si vacío, y `DELETE` convertido en **Baja Lógica** con preservación histórica).

### Error 13: Contaminación del espacio de trabajo con proyectos ajenos a EcoRAEE
* **Síntoma / Error Observado:**  
  La carpeta raíz de trabajo contenía mezclados proyectos no relacionados (sistema de cursos de maestría, app móvil Expo `asistente-estudiantil-movil`, asistente USB, deber de métodos de demostración y proyecto Hidrógeno Verde).
* **Causa Raíz:**  
  Almacenamiento de múltiples trabajos académicos del semestre en un mismo directorio de descargas.
* **Solución Aplicada (Commit `4d7f6bd`):**  
  Auditoría completa contra el documento oficial `Proyecto_Integrador_Quinto_Semestre.pdf`, extracción exclusiva de artefactos de **EcoRAEE Cloud** hacia `ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE/` y reestructuración del repositorio GitHub según estándares internacionales.

---

## 4. Verificación Actual del Estado del Sistema

| Componente | Estado Actual | Evidencia / Verificación |
| :--- | :---: | :--- |
| **Suite de Pruebas Backend (`test_api_plan.py`)** | **Pytest + Ruff (CP-01 a CP-16 + Seguridad)** | `evidence/test_results/ejecucion_pruebas_api_16_pass.txt` |
| **Servidor Producción EC2 (`ip-172-31-12-142`)** | **Activo bajo PM2 + Nginx Reverse Proxy** | `infrastructure/aws_cloud/03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md` |
| **Base de Datos Relacional** | **Dual SQLite / PostgreSQL RDS + T-SQL Fases 2 y 3** | `backend/app/database.py` y `database/sql_server/` |
| **Algoritmo Matemático (`Edmonds-Karp`)** | **Validado (3,100.0 kg/sem Base / 2,000.0 kg Contingencia)** | `math/02_demostracion_manual_flujo_maximo.md` y `CP-07/08/09` |
| **Documentación por Asignatura y Defensa** | **Completa (5 guías especializadas + banco sílabo)** | `docs/documentacion_por_materia/` |

## 5. Endurecimiento aplicado el 3 de diciembre de 2026

Se aplicó una segunda etapa técnica sin alterar los diagramas conceptuales ni las correcciones docentes:

- Se retiraron secretos y bypass de autenticación del código; los usuarios de demostración se crean únicamente con `backend/scripts/seed_dev.py` en desarrollo.
- Se sustituyó el hash SHA-256 fijo por bcrypt con salt aleatorio y se configuró CORS mediante `CORS_ORIGINS`.
- Se trasladó la inicialización de base de datos al `lifespan` de FastAPI, se activó `PRAGMA foreign_keys` y se habilitó SQLite temporal para pytest.
- Las evidencias se validan por MIME/extensión/tamaño, se nombran con UUID, se registran en `evidencia` y se entregan mediante URLs prefirmadas.
- La suite se migró a pytest con pruebas negativas de autenticación, RBAC, CORS y archivos inválidos; CI ejecuta Ruff y pytest.
- El puerto 8000 dejó de estar expuesto públicamente; el acceso productivo debe pasar por el reverse proxy HTTPS documentado en `infrastructure/aws_cloud/04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`.

*(Para decisiones continuas posteriores al 3 de diciembre, ver [`BITACORA_CONTEXTO_Y_DECISIONES.md`](BITACORA_CONTEXTO_Y_DECISIONES.md)).*
