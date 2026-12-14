# RESPONSABILIDADES POR INTEGRANTE — GRUPO 8 (ECORAEE CLOUD)

**Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)**  
**Proyecto Integrador — Quinto Semestre (2026)**  
**Metodología Colaborativa:** Modelo Ágil *Contract-First* (definido en [`PLAN_TRABAJO_3_INTEGRANTES_ECORAEE.md`](../memoria_tecnica/PLAN_TRABAJO_3_INTEGRANTES_ECORAEE.md))

---

Las referencias a EC2 y PM2 describen el trabajo anterior. Para la demostración modular, consultar la [guía vigente por integrante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md).

## 1. Resumen Ejecutivo de Distribución de Roles

| Integrante | Usuario GitHub / Identificador | Rol Principal | Asignaturas Lideradas | Carga Estimada |
| :--- | :---: | :--- | :--- | :---: |
| **Ihair Geordano Llamuca López** *(Tú)* | `A-Krycek` (`Estudiante 2`) | **Cloud & Backend Architect + Integrador General** | • Arquitectura en la Nube (AWS)<br>• Backend Core (FastAPI)<br>• Integración CI/CD y Estándar Repo | ~33.3% |
| **Daniel Fernando Pazmiño Mera** | `danixdy8` (`Estudiante 3`) | **Frontend UX/SPA & Enterprise/Society Lead** | • Frontend SPA & S3 Web<br>• Arquitectura Empresarial e Industrial (TO-BE)<br>• Innovación en la Sociedad | ~33.3% |
| **Matias Nicolas Herrera Cueva** | `Estudiante 1` | **Data & Algorithm Engineer** | • Sistemas de Gestión de Bases de Datos (EER / T-SQL)<br>• Estructuras Matemáticas Discretas (Edmonds-Karp) | ~33.3% |

> [!NOTE]
> **Regla de Defensa Conjunta (Sección 8.4 del Syllabus):** Aunque cada integrante lideró la construcción técnica de su bloque, durante la defensa final ante el tribunal **todos deben dominar la integración completa** entre negocio, matemática, datos, nube y frontend.

---

## 2. Detalle Exacto de Qué le Tocó a Cada Integrante

### 2.1 Ihair Geordano Llamuca López (`A-Krycek` — Cloud & Backend Architect + Integrador)

#### Lo que diseñaste, construiste y ejecutaste directamente:
1. **Arquitectura en la Nube AWS y Costo Cero (`04` / `infrastructure/aws_cloud/`):**
   * Diseño de infraestructura dentro del Free Tier (**\$0.00 USD/mes**), evitando NAT Gateway y aislando RDS en subredes privadas.
   * Plantilla IaC reproducible en CloudFormation (`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`): VPC, 4 subredes, Security Groups encadenados, RDS PostgreSQL 16.3, Bucket S3 privado con versionado e IAM Service Role (`EcoRAEE-EC2-ExecutionRole`).
   * Guía y cálculo matemático de disponibilidad / Downtime AWS (`guia_practica_downtime_aws.md` y simulador).
   * Reporte de despliegue y gestión de procesos en EC2 (`03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`) y configuración de reverse proxy HTTPS Nginx (`04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`).
2. **Backend API REST Core y Persistencia Dual (`backend/`):**
   * Integración real con Amazon S3 en `backend/app/routers/evidences.py` mediante `boto3` y URLs prefirmadas (commits `0d3bde4`, `e1aba2c`).
   * Refactorización eliminando SQLAlchemy por un motor nativo dual **SQLite / PostgreSQL RDS** (`AdaptableConnection` y `AdaptableCursor` en `backend/app/database.py`, commits `58356ef`, `0a03a03`), resolviendo el fallo de `lastrowid` en RDS.
   * Implementación completa del **Plan de Mejora API REST** (commit `995ff47`): consulta por ID numérico (`/devices/id/{id}`), filtros y paginación con metadatos (`?paginated=true`), cabecera `Location` en `POST` (201), actualización parcial `PATCH` y baja lógica inmutable (`activo = 0`, estado 8).
3. **Endurecimiento de Seguridad, Auditoría y Pruebas (Diciembre 2026):**
   * Remediación de los hallazgos críticos y altos de `AUDITORIA_CAMBIOS_NECESARIOS_ECORAEE.md`: eliminación de secretos y bypasses en código, migración a **bcrypt** real, creación de `backend/scripts/seed_dev.py`, protección RBAC + validación MIME/tamaño/UUID + tabla `evidencia` en `evidences.py`, CORS por entorno, `PRAGMA foreign_keys=ON`, y migración a `pytest` + `ruff`.
4. **Integración de Equipo, GitHub y Estándar Internacional:**
   * Fusión de ramas del equipo (PRs #1, #2, #3 y commit `509031e` con `danixdy8/Cambios_frontend`), saneamiento del árbol Git por archivos corruptos `\r` (`2a1622b`), desbloqueo de scroll fluido con branding UIDE, purga de proyectos ajenos y reorganización del repositorio bajo el estándar de 8 carpetas (`4d7f6bd`).
5. **Casos de Prueba Bajo tu Responsabilidad Directa:**
   * `CP-01` (Acceso por rol / RBAC), `CP-09` (Integración matemática desde BD), `CP-10` (Conectividad Cloud aislada), `CP-11` (IAM mínimo privilegio), `CP-12` (Despliegue reproducible IaC) y `CP-13` (Monitorización).

---

### 2.2 Daniel Fernando Pazmiño Mera (`danixdy8` — Frontend UX/SPA, S3 Web & Enterprise/Society)

#### Lo que diseñó, construyó y ejecutó:
1. **Frontend SPA y Experiencia de Usuario (`frontend/vanilla/`):**
   * Construcción inicial de vistas de inventario, custodia, diagnóstico, escáner QR, reportes y perfil con mínimo privilegio (`322f2a0`, `32e42ec`).
   * Implementación de validación **obligatoria de fotografía física** al registrar dispositivos en S3 (`createDevicePhoto`), autocompletado `<datalist>` de categorías/modelos, galería de tarjetas `.evidence-card` y detector automático de **Contenido Mixto (`HTTPS -> HTTP`)** en `app.js` (commits `72a3956`, `9f7a677`).
   * Administración del bucket S3 de frontend (`ecoraee-frontend-uide` en `us-east-2`) y coordinación de la instancia EC2 compartida.
2. **Arquitectura Empresarial e Industrial (`docs/arquitectura_empresarial/`):**
   * Co-liderazgo de diagnósticos AS-IS (Fase 1) y arquitectura objetivo TO-BE (`Grupo_Pazmino_Herrera_Llamuca_AEI02_EcoRAEE_TO-BE.docx`, diagramas `D1`–`D6`, `fb99f0f`).
3. **Innovación en la Sociedad (`innovation/`):**
   * Mapeo de actores visibles/invisibles, análisis Top-Down vs. Bottom-Up, justicia ambiental y preparación del pitch ejecutivo en inglés.
4. **Casos de Prueba Bajo su Responsabilidad Directa:**
   * `CP-14` (Trazabilidad extremo a extremo en interfaz) y `CP-15` (Usabilidad, accesibilidad e inclusión digital).

---

### 2.3 Matias Nicolas Herrera Cueva (Data & Algorithm Engineer — BDD & Matemática Discreta)

#### Lo que diseñó, construyó y ejecutó (en coordinación con el Grupo 8):
1. **Sistemas de Gestión de Bases de Datos (`database/`):**
   * Modelado conceptual EER en notación Peter Chen, modelo lógico normalizado 3FN/BCNF y mapeo físico (incluyendo corrección de entidad débil `DETALLE_MOVIMIENTO` con clave parcial `numero_linea` tras la retroalimentación del 19 de octubre).
   * Scripts oficiales SQL Server Fase 2 (`01_DDL.sql` a `04_consultas.sql`) y Fase 3 Grupo 8 (`05_vistas.sql`, `06_programables.sql`, `07_triggers.sql`, `08_transacciones.sql`) con vistas `VW_*`, SPs (`SP_REGISTRAR_EVALUACION_TECNICA`, `SP_TRANSFERIR_DISPOSITIVO`), función escalar `FN_DIAS_SIN_CIERRE_TRAZABILIDAD`, triggers `TRG_*` y demostración ACID (`COMMIT` vs `ROLLBACK` vs sin transacción).
   * Informe técnico de Fase 2 y Fase 3 (`Informe_Fase3_BDD_Grupo8.pdf`).
2. **Estructuras Matemáticas Discretas (`math/`):**
   * Formalización lógica proposicional de las reglas de negocio (`RN-01` a `RN-08`, tablas de verdad), conjuntos, relación de equivalencia y orden parcial POSET (`01_formalizacion_matematica_rf_md_02.md`).
   * Modelado del grafo de transporte $G=(V,E)$, demostración manual paso a paso hasta $3,100.00\text{ kg/sem}$ (`02_demostracion_manual_flujo_maximo.md`), dataset de red de Quito (`red_logistica_quito.json`) e implementación del algoritmo **Edmonds-Karp** (`edmonds_karp.py`).
3. **Casos de Prueba Bajo su Responsabilidad Directa:**
   * `CP-02` (Registro y lote único), `CP-03` (Transición de estado), `CP-04` (Integridad referencial), `CP-05` (Transacción ACID y Rollback), `CP-06` (Optimización SQL con índices), `CP-07` (Flujo máximo manual vs Python) y `CP-08` (Corte mínimo y cuellos de botella).

---

## 3. Guía Rápida de Qué Debe Saber Defender Cada Integrante Sobre las Partes del Otro

* **Si te preguntan a ti (Ihair) sobre Base de Datos o Matemática:**  
  Recuerda que el DDL académico completo tiene **51 tablas** (`01_DDL.sql`), mientras el MVP backend usa **16 tablas en v005, incluidas las 11 iniciales, arista_red, movimiento, detalle_movimiento y dos tablas técnicas** (`MATRIZ_CORRESPONDENCIA_DATOS.md`), que corregimos `DETALLE_MOVIMIENTO` añadiendo clave parcial `numero_linea`, y que tu router `/network/optimize-flow` consume directamente `edmonds_karp.py` con $O(V \cdot E^2)$ obteniendo **3,100 kg/sem** (base) y **2,000 kg/sem** (contingencia).
* **Si le preguntan a Daniel sobre Cloud o Backend:**  
  El formulario exige una foto. Comprobar la subida y la lectura posterior. Compose usa almacenamiento local y la plantilla AWS prevé S3 privado. CloudFront sirve el portal y remite las rutas de las cuatro API al balanceador que distribuye hacia ECS Fargate.
* **Si le preguntan a Matias sobre Cloud o Arquitectura Empresarial:**  
  Separar el diseño académico NODO_RED y ARISTA_RED del esquema reducido en PostgreSQL. La migración v003 incorpora arista_red con códigos directos de origen y destino. El resultado de ejemplo requiere una prueba adicional con datos reales de red para acreditar CP-09.
