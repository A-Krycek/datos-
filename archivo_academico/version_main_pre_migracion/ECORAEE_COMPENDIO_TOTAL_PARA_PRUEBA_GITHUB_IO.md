# COMPENDIO MAESTRO ECORAEE CLOUD — BASE COMPLETA PARA PRUEBA INTERACTIVA (`GITHUB.IO`)

**Propósito de este documento:** Reunir en un **único archivo Markdown estructurado por módulos** todo el conocimiento técnico, académico, arquitectónico, matemático, de base de datos, nube AWS, innovación social, seguridad, historial de errores y responsabilidades del equipo **EcoRAEE Cloud** (UIDE / ASU — Quinto Semestre 2026), listo para transformarse en una **plataforma de pruebas interactivas estática en GitHub Pages (`github.io`)**.

> [!TIP]
> **Arquitectura recomendada para `github.io`:** Se sugiere usar este compendio para generar una **SPA estática (HTML + CSS + JS puro sin backend)** con un **Selector Modular de 6 Evaluaciones + Simulador de Defensa Final**, en lugar de un único cuestionario plano gigante. Así cada estudiante practica módulo por módulo o rinde el simulacro integrado.

---

## MÓDULO 0 — CONTEXTO GLOBAL, EQUIPO Y REGLAS DEL PROYECTO

### 0.1 Ficha Técnica del Proyecto
* **Nombre:** EcoRAEE Cloud — Plataforma Cloud para la Gestión, Trazabilidad y Optimización de Residuos Electrónicos en un Ecosistema de Economía Circular.
* **Institución:** Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU) — Ingeniería en Sistemas de Información (Quinto Semestre 2026).
* **Contexto Operativo:** Campus universitarios (Matriz, Granados, Taller Lab-300) y red de recicladores/beneficiarios en Quito, Ecuador.
* **Asignaturas Integradas (5):**
  1. Arquitectura Empresarial e Industrial (Ing. Iván Galo Reyes Chacón)
  2. Estructuras Matemáticas Discretas
  3. Sistemas de Gestión de Bases de Datos (Ing. María del Carmen Salazar Torres)
  4. Arquitectura en la Nube (AWS)
  5. Innovación en la Sociedad

### 0.2 Responsabilidades por Integrante (Grupo 8 — Modelo Ágil *Contract-First*)
| Integrante | GitHub | Rol | Lo que Construyó / Lidera | Casos de Prueba |
| :--- | :---: | :--- | :--- | :---: |
| **Ihair Geordano Llamuca López** | `A-Krycek` | **Cloud & Backend Architect + Integrador** | Arquitectura AWS \$0.00/mes, CloudFormation IaC, Nginx HTTPS, PM2 en EC2, Backend FastAPI, eliminación de SQLAlchemy por motor dual SQLite/RDS, router S3 `evidences.py`, Plan de Mejora REST (`GET /id/{id}`, paginación, `PATCH`, baja lógica), endurecimiento de seguridad (`bcrypt`, `seed_dev.py`, RBAC S3, CORS), limpieza Git `\r` y estandarización del repo. | `CP-01`, `CP-09` a `CP-13` |
| **Daniel Fernando Pazmiño Mera** | `danixdy8` | **Frontend UX/SPA & Enterprise/Society Lead** | Interfaz SPA Vanilla, validación obligatoria de foto S3 en registro, `<datalist>` categorías/modelos, tarjetas `.evidence-card`, detección de Contenido Mixto (`HTTPS -> HTTP`), administración de bucket S3 web, coautoría en `AEI-02` TO-BE e Innovación Social. | `CP-14`, `CP-15` |
| **Matias Nicolas Herrera Cueva** | — | **Data & Algorithm Engineer** | Modelo EER Chen (corrección de clave parcial `numero_linea` en `DETALLE_MOVIMIENTO`), scripts T-SQL Fase 2 (`01_DDL`–`04_consultas`) y Fase 3 (`05_vistas`–`08_transacciones` ACID), formalización matemática lógica/conjuntos y demostración manual **Edmonds-Karp** (`3,100 kg/sem`). | `CP-02` a `CP-08` |

### 0.3 Reglas de Negocio Nucleares (`RN-01` a `RN-08`)
* **RN-01:** Todo dispositivo posee identificador único (`codigo_qr`) y conserva su historial inmutable de estados (baja lógica `activo = 0` + estado `8`, nunca borrado destructivo).
* **RN-02:** Solo un técnico autorizado (`ROL_TECNICO` o `ROL_ADMIN`) registra evaluaciones o cambia clasificación técnica.
* **RN-03:** Un movimiento no puede cerrarse si origen, destino, responsable o evidencia están incompletos.
* **RN-04:** Un dispositivo clasificado como `NO_RECUPERABLE` (o `RECICLABLE`) **nunca** puede asignarse a un beneficiario social (bloquea *dumping* tecnológico).
* **RN-05:** La cantidad transferida por una arista logística no puede superar su capacidad máxima semanal $c(u,v)$.
* **RN-06:** Toda transacción de inventario actualiza origen y destino de forma **atómica** (ACID).
* **RN-07:** Las evidencias en S3 son privadas y accesibles solo mediante **Presigned URLs** temporales para roles autorizados.
* **RN-08:** El cierre de trazabilidad (`TRAZABILIDAD_CERRADA`) exige un destino final confirmado y fecha válida (`TRG_PREVENIR_CIERRE_SIN_DESTINO_FINAL`).

---

## MÓDULO 1 — ARQUITECTURA EMPRESARIAL E INDUSTRIAL (CARGA PRINCIPAL DE DEFENSA)

### 1.1 Fundamentos, Artefactos CSVLOD y Marcos de Referencia
* **Arquitectura Empresarial (EA):** Alineación integral entre estrategia, negocio, información, aplicaciones y tecnología; EcoRAEE no es software aislado sino transformación de un `AS-IS` fragmentado (hojas Excel, pérdida de custodia, problemas `P-01` a `P-06`) hacia un `TO-BE` trazable (`AEI-02`).
* **Six Types of EA Artifacts (CSVLOD) en EcoRAEE:**
  1. *Considerations:* Reglas `RN-01`..`RN-08` y `ADR-001`..`ADR-005`.
  2. *Standards:* Catálogo de Estándares TOGAF Fase D (Python, FastAPI, PostgreSQL 16, BPMN 2.0, PM2).
  3. *Visions:* Vista integrada `D6` y propuesta de economía circular.
  4. *Landscapes:* Mapa de 10 Capacidades `D1` (`CAP-01`..`CAP-10`) y Blueprint AWS.
  5. *Outlines:* Gap Analysis AS-IS vs TO-BE y Roadmap en 3 horizontes.
  6. *Designs:* Modelo EER Chen, DDL, BPMN XML, CloudFormation YAML.
* **TOGAF vs. Zachman:**
  * **Zachman** es una matriz taxonómica ($6 \times 6$: *What, How, Where, Who, When, Why*) que verifica cobertura de artefactos, pero no indica pasos de transformación.
  * **TOGAF ADM** sí provee el método iterativo (Fases A–H) para transicionar de `AS-IS` a `TO-BE`. En **TOGAF Fase D (Technology Architecture)** usamos dos catálogos esenciales: **Technology Standards Catalog** (estándares aprobados) y **Technology Portfolio Catalog** (activos desplegados reales), más la **Application/Technology Matrix** y **Processing Diagram**.
* **Entornos IT vs. OT, ISA-95, RAMI 4.0 e IEC 61499:**
  * **IT vs. OT:** En **IT** priorizamos tríada **C-I-A** (*Confidencialidad* primero: JWT, S3 privado, RBAC). En **OT/Industrial** priorizamos tríada **A-I-C** (*Disponibilidad y Safety físico* primero: un parche/reinicio intempestivo detiene maquinaria o pone vidas en riesgo).
  * **ISA-95 (Purdue Model):** Nivel 0 Proceso físico (residuos/banda) $\to$ Nivel 1 Sensores (básculas, lectores QR, cámaras) $\to$ Nivel 2 Control/PLC/SCADA $\to$ Nivel 3 **MES/MOM** (núcleo taller/bodega de EcoRAEE: `ORDEN_TRABAJO`, `INVENTARIO`, `EVALUACION_TECNICA`) $\to$ Nivel 4 **ERP/Nube** (AWS Cloud, Edmonds-Karp, reportes).
  * **RAMI 4.0 (3D):** 6 Capas verticales + Ciclo de vida/Valor IEC 62890 + Niveles jerárquicos de producto a mundo conectado. **IEC 61499** modela bloques funcionales distribuidos dirigidos por eventos (ej. evento `QR_Leido` activa desvío físico).

### 1.2 Componentes TO-BE (`D1`–`D6`), Monolito Modular, Gobierno y Tendencias
* **Diagramas `D1` a `D6` (`.bpmn`, `.mmd`, `.png`):**
  * `D1`: 10 capacidades (`CAP-01`..`CAP-10`).
  * `D2`: BPMN 2.0 con 1 Pool, **5 carriles/lanes** (Generador, Operador, Técnico, Logística, Gestor/Beneficiario), 14 actividades y **3 compuertas XOR** de clasificación técnica.
  * `D3`: 10 Objetos de Información (`OI-01`..`OI-10`) con Data Owners y minimización de datos (`RNF-10`).
  * `D4`: Portal SPA + 8 módulos lógicos (`auth`, `devices`, `evidences`, `network`, etc.).
  * `D5`: 7 componentes AWS (`TEC-01`..`TEC-07`).
  * `D6`: Vista transversal integrada Actor $\to$ Proceso $\to$ Capacidad $\to$ Información $\to$ App $\to$ Tecnología.
* **Dilema Monolito Modular vs. Microservicios:** Se eligió **Monolito Modular en FastAPI** porque 5 microservicios independientes introducirían complejidad distribuida (Saga en vez de ACID local), latencia entre servicios y costos fuera de AWS Free Tier (*YAGNI*). Las fronteras internas claras por router permiten extraer módulos a microservicios/Lambda en el futuro sin reescribir el núcleo.
* **Gobierno, Change Management y Tendencias:**
  * **Gobierno / ARB:** Registrado en `ADR-001` a `ADR-005` y validado automáticamente en CI (`pytest` + `ruff`).
  * **Change Management (ADKAR):** Vencer resistencia de operadores a la foto obligatoria en S3 mostrando que la foto respalda su custodia legal, reduciendo fricción UX con `<datalist>` y escaneo QR.
  * **Tendencias Futuras:** **IA/ML** (visión artificial sobre fotos S3 para pre-clasificar daños y predicción de demanda de residuos), **Big Data** (Data Lake en S3 + OLAP nacional), **Edge Computing** (nodos locales *store-and-forward* en acopios rurales sin internet estable) y **Green IT** (*Green by IT*: reutilización circular; *Green in IT*: instancia única `t3.micro` burstable, SPA Vanilla sin sobrecarga de build, \$0.00/mes).

---

## MÓDULO 2 — ESTRUCTURAS MATEMÁTICAS DISCRETAS

### 2.1 Formalización Lógica y Conjuntos (`RF-MD-01`, `RF-MD-02`)
* **Lógica Proposicional (`RN-04`):** Sea $p$: clasificación `NO_RECUPERABLE`, $q$: destino `BENEFICIARIO`, $r$: autorización de salida. Regla: $(p \land q) \rightarrow \neg r$ (equivale por contraposición a $r \rightarrow \neg(p \land q)$). Única fila falsa en tabla de verdad: $p=\text{V}, q=\text{V}, r=\text{V}$.
* **Relación de Equivalencia ($\sim_{cat}$):** Particiona el inventario $D$ en clases disjuntas por categoría de hardware (reflexiva, simétrica, transitiva).
* **Orden Parcial POSET $(S, \preceq)$:** Modela el ciclo de vida de estados (`REGISTRADO` $\preceq \dots \preceq$ `TRAZABILIDAD_CERRADA`) en un Diagrama de Hasse; es **antisimétrica**, prohibiendo regresiones cíclicas tras cerrar la trazabilidad.
* **Funciones:** Evaluación técnica $f_{eval}: D_{eval} \to K$ y ubicación atómica $f_{inv}: D_{activo} \to C$.

### 2.2 Red de Flujo y Algoritmo Edmonds-Karp (`RF-MD-03` a `RF-MD-05`, `CP-07`, `CP-08`, `CP-09`)
* **Red Dirigida:** $\mathcal{N} = (V, E, c, s^*, t^*)$ con nodos virtuales **Superfuente ($s^*$)** y **Supersumidero ($t^*$)** para unificar múltiples centros origen (`MATRIZ`, `GRANADOS`) y destinos finales (`RECICLADOR`, `BENEFICIARIO`).
* **¿Por qué Edmonds-Karp (BFS) vs. Ford-Fulkerson (DFS)?** DFS depende de la magnitud numérica de las capacidades $O(E \cdot |f^*|)$, mientras que **BFS** siempre toma el camino aumentante más corto en aristas garantizando complejidad polinómica **$O(V \cdot E^2)$**.
* **Aristas residuales inversas:** Permiten cancelar o redirigir flujo asignado previamente ($c_f(v,u) = f(u,v)$) sin reiniciar el algoritmo.
* **Resultados Comprobados Manualmente y en Python (`edmonds_karp.py` + `GET /api/v1/network/optimize-flow`):**
  * **Escenario BASE:** **Flujo Máximo = $3,100.00\text{ kg/semana}$** en 4 iteraciones BFS (iteración 5 sin camino). Corte mínimo $S = \{s^*, \text{MATRIZ}, \text{GRANADOS}, \text{TALLER}\}$, $T = \{\text{RECICLADOR}, \text{BENEFICIARIO}, t^*\}$. Aristas críticas: $(\text{MATRIZ}, \text{RECICLADOR}) = 1500$, $(\text{TALLER}, \text{RECICLADOR}) = 1000$, $(\text{TALLER}, \text{BENEFICIARIO}) = 600$ $\implies C(S,T) = 3,100.00\text{ kg/sem}$.
  * **Escenario CONTINGENCIA:** Estrangulando `MATRIZ -> RECICLADOR` de $1500$ a $400\text{ kg}$, el flujo cae a **$2,000.00\text{ kg/semana}$** (**$-35.5\%$**), demostrando saturación en la vía sur.

---

## MÓDULO 3 — SISTEMAS DE GESTIÓN DE BASES DE DATOS

### 3.1 Modelo EER, Corrección Docente y Correspondencia de Tablas (`MATRIZ_CORRESPONDENCIA_DATOS.md`)
* **Corrección del 19 de Octubre (Ing. María del Carmen Salazar Torres):**
  1. Se añadió la **clave parcial / discriminador** `numero_linea` con subrayado discontinuo a la entidad débil `DETALLE_MOVIMIENTO` en Chen (PK compuesta `(id_movimiento, numero_linea)` + `UNIQUE (id_movimiento, id_dispositivo)`).
  2. Se eliminó terminología comercial ajena ("clientes, precios, facturas") sustituyéndola por dominios RAEE.
* **Sinceridad de Alcance (Auditado `A-01`):**
  * **Modelo Académico Completo (`database/sql_server/fase3_grupo8/01_DDL.sql`):** **51 tablas** normalizadas en 3FN/BCNF (y 56 en `modelo fisico.sql` inicial), con índice único filtrado para IMEI (`WHERE imei IS NOT NULL`).
  * **Superficie MVP Implementada en API (`backend/app/database.py`):** **11 tablas operativas** (`rol_sistema`, `usuario`, `categoria_dispositivo`, `centro_acopio`, `lote`, `estado_dispositivo`, `dispositivo`, `historial_estado`, `evaluacion_tecnica`, `destino_final` + `evidencia` para metadatos S3).

### 3.2 Programabilidad SQL Server (Fase 3 Grupo 8) y Persistencia Dual Backend
* **Vistas (`05_vistas.sql`):** `VW_DISPOSITIVOS_ESTADO_ACTUAL`, `VW_INVENTARIO_CENTRO_ESTADO`, `VW_DISPOSITIVOS_PENDIENTES_EVALUACION`.
* **Procedimientos y Función (`06_programables.sql`):** `SP_REGISTRAR_EVALUACION_TECNICA`, `SP_TRANSFERIR_DISPOSITIVO` (transacción atómica), `FN_DIAS_SIN_CIERRE_TRAZABILIDAD`.
* **Triggers (`07_triggers.sql`):** `TRG_DISPOSITIVO_GUARDAR_HISTORIAL` (`AFTER UPDATE` cierra `fecha_fin` previa e inserta nueva secuencia inmutable) y `TRG_PREVENIR_CIERRE_SIN_DESTINO_FINAL` (impide cierre sin destino).
* **Banco ACID (`08_transacciones.sql`):**
  * *Caso A:* Transferencia válida con `COMMIT`.
  * *Caso B:* Error forzado con `ROLLBACK` total (integridad preservada).
  * *Caso C:* Mismo error **sin** transacción (evidencia corrupción parcial de datos).
* **Motor Dual Nativo sin SQLAlchemy (`backend/app/database.py`):** Se eliminó SQLAlchemy (que generaba conflictos de `lastrowid` en RDS) y se construyó `AdaptableConnection` / `AdaptableCursor` sobre `sqlite3` (desarrollo/pytest con `PRAGMA foreign_keys = ON`) y `psycopg2` (producción PostgreSQL RDS usando `RETURNING` y `%s`), inicializado de forma controlada en el `lifespan` de FastAPI.
* **Baja Lógica (`DELETE /api/v1/devices/{identifier}`):** Establece `activo = 0`, registra estado `8` en `historial_estado` y devuelve `204 No Content`.

---

## MÓDULO 4 — ARQUITECTURA EN LA NUBE (AWS), SEGURIDAD Y RESILIENCIA

### 4.1 Infraestructura AWS Costo Cero (\$0.00 USD/mes)
* **Estrategia de Ahorro:** Subredes públicas (`10.0.1.0/24`, `10.0.2.0/24`) para EC2 `t3.micro` y subredes privadas (`10.0.11.0/24`, `10.0.12.0/24`) para RDS PostgreSQL 16.3 `db.t3.micro` (`PubliclyAccessible: false`). **Se evita AWS NAT Gateway** (ahorro de $\sim\$32.40\text{ USD/mes}$), manteniendo aislamiento de BD mediante Security Groups encadenados (`DatabaseSecurityGroup` acepta TCP `5432` exclusivamente desde `BackendSecurityGroup`).
* **Plantilla IaC:** `02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml` (reproducibilidad `RNF-09` / `CP-12`).
* **IAM Mínimo Privilegio:** `EcoRAEE-EC2-ExecutionRole` sin Access Keys en el código; permisos limitados a `s3:PutObject`, `s3:GetObject`, `s3:ListBucket` sobre el ARN de su bucket y logs `/aws/ecoraee/*`.
* **Amazon S3 Evidencias:** Bucket privado con `BlockPublicAcls/Policy/RestrictPublicBuckets = true`, versionamiento habilitado y entrega exclusiva por **Presigned URLs** (expiración 3600 s).

### 4.2 Operación en EC2, PM2, Nginx HTTPS y Matemática de Downtime
* **Gestión de Procesos en EC2 (`ip-172-31-12-142`):** Migración desde Uvicorn manual (`PID 5182`) hacia **PM2** (`pm2 start`, `pm2 save`, `pm2 startup`) escuchando internamente en `127.0.0.1:8000`, con reverse proxy **Nginx HTTPS** (`04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`, puerto 8000 cerrado al público, tráfico público solo por `443` / `80 -> 443`).
* **Cálculo de Downtime Anual ($525,600\text{ min/año} = 365 \times 24 \times 60$):**
  * Fórmula: $\text{Downtime}_{\text{min}} = (1 - A) \times 525,600$.
  * EC2 Single Instance ($99.5\%$ SLA): $0.005 \times 525,600 = \mathbf{2,628\text{ min/año}}$ ($43.8\text{ h}$).
  * RDS Multi-AZ ($99.95\%$ SLA): $\mathbf{262.8\text{ min/año}}$ ($4.38\text{ h}$).
  * ALB / EC2 Multi-AZ ($99.99\%$ SLA): $\mathbf{52.56\text{ min/año}}$ ($0.876\text{ h}$).
  * Arquitectura serie: $A_{\text{total}} = A_1 \times A_2 \times \dots \times A_n$. Arquitectura paralelo ($k$ réplicas): $A_{\text{paralelo}} = 1 - (1 - A)^k$.

### 4.3 Endurecimiento de Seguridad Aplicado (Remediación de Auditoría 3-Dic-2026)
1. **Secretos y Auth:** Eliminadas contraseñas/claves por defecto y puertas traseras de `config.py`, `.env.example`, `auth.py`, `security.py` y `app.js`. Hashes con **bcrypt + salt aleatorio** vía Passlib. Script `backend/scripts/seed_dev.py` prohibido si `ENVIRONMENT=production`.
2. **S3 y RBAC:** `/evidences/upload/{qr}` y `/evidences/list/{qr}` protegidos con `RoleChecker`, validación de MIME (`image/jpeg`, `image/png`, `image/webp`), límite de **5 MB**, nombres aleatorios UUID en S3 y persistencia en tabla `evidencia`.
3. **CORS y XSS:** `CORS_ORIGINS` explícito por variable de entorno (sin `["*"]` con credenciales), configuración desacoplada en `frontend/vanilla/config.js` y sanitización contra XSS en renderizado.
4. **Calidad Automatizada (`ci.yml`):** Suite migrada a **pytest** con SQLite temporal por ejecución (`test_api_plan_cp01_to_cp16` + 5 pruebas negativas de credencial inválida, JWT alterado, RBAC 403, archivo S3 inválido y CORS rechazado) + linter `ruff`.

---

## MÓDULO 5 — INNOVACIÓN EN LA SOCIEDAD Y PITCH EJECUTIVO

* **Articulación Híbrida (`RF-IN-02`):** Une trazabilidad formal (*Top-Down*) con accesibilidad e inclusión económica para **recicladores de base informales** (*Bottom-Up*).
* **Actores Poco Visibles y Asimetrías (`RF-IN-01`):** Recicladores informales (expuestos a plomo/mercurio sin protección) y comunidades educativas rurales (riesgo de recibir chatarra inservible).
* **Cambios Concretos de Ética sobre el Software (Criterio 10):**
  1. Minimización de datos y anonimización sintética (`RNF-10`, sin datos personales reales).
  2. Certificación obligatoria de borrado seguro (NIST SP 800-88) antes de donar equipos.
  3. Regla `RN-04` bloqueando donación de hardware `NO_RECUPERABLE` (*justicia ambiental*).
  4. Controles de accesibilidad UI (`large-font`, alto contraste, `CP-15`).
* **KPIs de Impacto (`RF-IN-04`):**
  * **TRC (Tasa de Recuperación Circular):** $(\text{Kg Reacondicionados} + \text{Kg Reciclados}) / \text{Kg Totales} \times 100$.
  * **BDR (Brecha Digital Reducida):** Estudiantes beneficiados con hardware ($\ge 2\text{ años}$ vida útil).
  * **$\text{CO}_2\text{e}$ Evitado:** $\text{Kg Reutilizados} \times 1.85\text{ kg CO}_2\text{e/kg}$.
* **Pitch en Inglés (`executive_pitch_en.md`):** $<3\%$ de los RAEE en Ecuador tienen trazabilidad formal (frente a $>53$ millones de toneladas/año globales); EcoRAEE resuelve esto a \$0.00/mes con impacto ambiental y educativo.

---

## MÓDULO 6 — ERRORES REALES RESUELTOS Y PRUEBAS DE INTEGRACIÓN (`CP-01` A `CP-16`)

### 6.1 Resumen de Fallos Críticos Superados en el Proyecto
1. **Rutas con `\r` en Git/Windows:** Limpieza del índice NTFS (`2a1622b`).
2. **Scroll bloqueado en Frontend:** Corrección de `overflow: hidden; max-height: 100vh;` hacia `overflow-y: auto` con sidebar `sticky` e identidad UIDE (`#920049`, `#E8A701`).
3. **Mixed Content (`HTTPS` S3 vs `HTTP` EC2):** Detección proactiva en frontend + solución definitiva con Reverse Proxy Nginx HTTPS (`443`).
4. **Fallo `lastrowid` en RDS / incompatibilidad SQLAlchemy:** Creación de `AdaptableCursor` con `RETURNING` para PostgreSQL.
5. **Ausencia de `systemd` en EC2:** Migración a **PM2** con arranque persistente.
6. **Brechas de Auditoría del 3 Dic:** Remediadas con `bcrypt`, `seed_dev.py`, RBAC S3 + UUID + tabla `evidencia`, `PRAGMA foreign_keys=ON`, `lifespan` y `pytest`.

### 6.2 Mapa Rápido de Pruebas Verificadas
* **CP-01:** Login JWT + RBAC (`401`/`403` negativos).
* **CP-02 / CP-03:** `POST /devices` retorna `201 Created` + cabecera `Location` y bloquea QR duplicado (`409`).
* **CP-04 / CP-05 / CP-12:** Baja lógica `DELETE` (`204 No Content`, `activo=0`, evento estado `8` preservado) y pruebas ACID Commit/Rollback.
* **CP-07 / CP-08 / CP-09:** Cálculo Edmonds-Karp desde BD (`3,100 kg/sem` Base, `2,000 kg/sem` Contingencia).
* **CP-10 / CP-11 / CP-12 / CP-13:** Conectividad VPC aislada, IAM mínimo privilegio, CloudFormation IaC y monitoreo `/health` + PM2 + CloudWatch.
* **CP-14 / CP-15:** Trazabilidad completa con foto S3 validada + accesibilidad UI.

---

## MÓDULO 7 — ESPECIFICACIÓN PARA GENERAR LA PRUEBA INTERACTIVA EN `GITHUB.IO`

Para construir el sitio estático en GitHub Pages (`index.html` + `app.js` + `styles.css` con colores UIDE `#920049` / `#E8A701`), se recomienda estructurar **6 baterías interactivas seleccionables**:

1. **Quiz 1 — Arquitectura Empresarial e Industrial (15–20 preguntas):** TOGAF Fase D (catálogos/matrices), Zachman, RAMI 4.0, ISA-95, BPMN XOR, Monolito vs Microservicios, IT vs OT ciberseguridad, ADKAR y Green IT.
2. **Quiz 2 — Matemática Discreta y Edmonds-Karp (10 preguntas + minicalculadora):** Tablas de verdad `RN-04`, POSET antisimetría, BFS vs DFS ($O(V \cdot E^2)$), cálculo de flujo residual y corte mínimo (`3100` vs `2000`).
3. **Quiz 3 — Bases de Datos y ACID (12 preguntas):** Entidad débil `DETALLE_MOVIMIENTO` (`numero_linea`), 51 tablas DDL vs 11 MVP, triggers `AFTER UPDATE`, casos ACID A/B/C, índice filtrado IMEI y motor dual `sqlite3`/`psycopg2`.
4. **Quiz 4 — Cloud AWS, Seguridad y Downtime (12 preguntas + calculadora SLA):** Costo \$0 sin NAT Gateway, Security Groups encadenados, IAM Roles, S3 Presigned URLs + 5 MB/UUID, PM2 + Nginx 443, fórmula $525,600 \times (1 - A)$.
5. **Quiz 5 — Innovación Social y Pitch Bilingüe (8 preguntas):** Top-Down vs Bottom-Up, actores poco visibles, `RNF-10`, borrado NIST SP 800-88, KPIs `TRC`/`BDR`/`CO2e` y preguntas en inglés.
6. **Simulador de Defensa Final (20 preguntas aleatorias cruzadas):** Combina preguntas de todas las materias + errores reales resueltos (`\r`, `lastrowid`, Mixed Content, auditoría) + preguntas específicas por rol (`Ihair`, `Daniel`, `Matias`).
