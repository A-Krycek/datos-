# BANCO EXHAUSTIVO DE PREGUNTAS Y DILEMAS DE DEFENSA — ARQUITECTURA EMPRESARIAL E INDUSTRIAL (SEMANAS 1–16)

**Asignatura:** Arquitectura Empresarial e Industrial (`05-SIN-A`)  
**Docente:** Ing. Iván Galo Reyes Chacón  
**Proyecto Base de Aplicación:** EcoRAEE Cloud (UIDE / ASU — Quinto Semestre)  
**Cobertura:** Unidad 1 (Semanas 1–5), Unidad 2 (Semanas 6–8), Unidad 3 (Semanas 9–11), Unidad 4 y Tendencias (Semanas 12–16)

---

## UNIDAD 1: FUNDAMENTOS Y MARCOS DE REFERENCIA DE ARQUITECTURA EMPRESARIAL E INDUSTRIAL (SEMANAS 1–5)

### Tema 1.1 – 1.3: Conceptos Clave, Alineación Negocio-TI, Artefactos EA y Nube

**P1. ¿Qué es la Arquitectura Empresarial (EA) y cómo demuestran que EcoRAEE Cloud no es simplemente "una aplicación web", sino una solución de Arquitectura Empresarial?**  
> **Respuesta Modelo:**  
> La Arquitectura Empresarial es el plano integral y coherente que alinea la estrategia del negocio con los procesos, la información, las aplicaciones y la infraestructura tecnológica de una organización. EcoRAEE Cloud demuestra ser EA porque no partimos programando pantallas; primero diagnosticamos el problema organizacional de fragmentación en el `AS-IS`, formalizamos 10 capacidades empresariales (`CAP-01` a `CAP-10`), modelamos procesos en BPMN 2.0 (`D2`), definimos objetos de información (`D3`), los aterrizamos en módulos lógicos de aplicación (`D4`: `auth`, `devices`, `evidences`, `network`), y los desplegamos sobre infraestructura tecnológica segura en AWS (`D5`: VPC, EC2, RDS, S3) bajo gobierno mediante ADRs.

**P2. Según el enfoque de los "Six Types of Enterprise Architecture Artifacts" (CSVLOD: Considerations, Standards, Visions, Landscapes, Outlines, Designs), identifique un artefacto real de su proyecto para cada uno de los 6 tipos.**  
> **Respuesta Modelo:**  
> 1. **Considerations (Principios y Reglas):** Los principios arquitectónicos y reglas de negocio (`RN-01` a `RN-08`, ej. `RN-04` prohibición de donar chatarra a beneficiarios) más los 5 `ADR` en `docs/adr/`.  
> 2. **Standards (Estándares):** El *Technology Standards Catalog* de Fase D (Python 3.10+, FastAPI, PostgreSQL 16, BPMN 2.0, PM2) y los casos de prueba oficiales `CP-01` a `CP-15`. El CP-16 es interno. PM2 corresponde al monolito anterior.
> 3. **Visions (Visiones):** La propuesta de valor y arquitectura objetivo resumida en la vista integrada `D6_Vista_Integrada_TO-BE` y el objetivo de economía circular.  
> 4. **Landscapes (Mapas de Panorama):** El mapa de capacidades `D1_Mapa_Capacidades_TO-BE` y el *Technology Portfolio Catalog* / blueprint AWS (`01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md`).  
> 5. **Outlines (Esbozos de Solución):** El análisis de brechas (`Gap Analysis`) y la hoja de ruta de transformación entre AS-IS y TO-BE en `AEI-02`.  
> 6. **Designs (Diseños Detallados):** El diagrama EER normalizado, los scripts DDL (`01_DDL.sql`), la plantilla CloudFormation (`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`) y los diagramas BPMN ejecutables.

**P3. Dilema Gerencial: En la empresa/universidad dicen que implementar Arquitectura Empresarial retrasa el desarrollo del software ("burocracia innecesaria"). ¿Qué beneficios concretos obtuvo su equipo gracias a hacer EA antes y durante el desarrollo, y cuál fue el principal reto?**  
> **Respuesta Modelo:**  
> **Beneficios reales:** Evitamos reprocesos costosos y "código espagueti": gracias al análisis de brechas y al modelo `D3` detectamos tempranamente la necesidad de baja lógica (`activo = 0`) en vez de `DELETE` físico y la integración directa entre BD y el módulo matemático Edmonds-Karp.  
> **Principal reto:** Mantener sincronizados los artefactos arquitectónicos con la velocidad real de cambios en el código (por ejemplo, cuando migramos de SQLAlchemy a adaptador nativo dual o de React/Vite a SPA Vanilla montada en `/app`), lo cual resolvimos con **Agile Architecture** y documentando cambios inmediatos mediante ADRs.

---

### Tema 1.4 & 2.3 – 2.4: Entornos Empresariales (IT) vs. Entornos Industriales (OT), RAMI 4.0, ISA-95 e IEC 61499

**P4. ¿Cuál es la diferencia fundamental entre un entorno empresarial tradicional (IT) y un entorno industrial (OT), y dónde se ubica EcoRAEE Cloud?**  
> **Respuesta Modelo:**  
> Un entorno **IT (Empresarial)** gestiona datos transaccionales, usuarios, finanzas y aplicaciones web donde la prioridad suele ser la confidencialidad y flexibilidad (*CIA*). Un entorno **OT (Industrial)** opera maquinaria física, sensores, PLCs y líneas de producción en tiempo real donde una falla detiene una planta física o pone en riesgo vidas humanas (*Safety & Availability* primero).  
> **En EcoRAEE Cloud**, operamos principalmente en la capa **IT / Empresarial y Logística** (trazabilidad, inventarios, AWS), pero interactuamos con operaciones físicas de planta (bodegas de acopio, estaciones de pesaje, talleres de desensamble y plantas recicladoras), lo que nos obliga a respetar el puente **IT/OT**.

**P5. Si EcoRAEE Cloud escalara a una planta automatizada de reciclaje de RAEE con bandas transportadoras y sensores de peso/visión, ¿cómo se mapearía según el modelo ISA-95 (Pirámide de Purdue)?**  
> **Respuesta Modelo:**  
> * **Nivel 0 (Proceso Físico):** Los residuos electrónicos en la banda transportadora, trituradoras y estaciones de pesaje.  
> * **Nivel 1 (Sensores y Actuadores):** Básculas digitales, cámaras de visión artificial y escáneres ópticos de QR.  
> * **Nivel 2 (Control / SCADA / PLC):** Controladores que desvían físicamente el equipo según su peso o clasificación (por ej. compuerta mecánica hacia reutilización o reciclaje).  
> * **Nivel 3 (MES / MOM - Gestión de Operaciones):** Equivalente al núcleo operativo de **EcoRAEE** en taller (`ORDEN_TRABAJO`, `EVALUACION_TECNICA`, `INVENTARIO` en bodega, trazabilidad de lote).  
> * **Nivel 4 (ERP / Negocio y Nube):** Planificación estratégica, **optimización matemática de red (Edmonds-Karp)**, certificados ambientales, reportes ejecutivos y analítica en **AWS Cloud**.

**P6. ¿Cómo relaciona los tres ejes de RAMI 4.0 (Reference Architectural Model Industrie 4.0) y el estándar IEC 61499 con un sistema ciberfísico de reciclaje?**  
> **Respuesta Modelo:**  
> **RAMI 4.0** organiza una arquitectura industrial en 3 dimensiones: 1) **Capas** (Asset, Integration, Communication, Information, Functional, Business), 2) **Ciclo de Vida y Flujo de Valor (IEC 62890)** desde tipo/diseño hasta instancia en operación y fin de vida, y 3) **Niveles Jerárquicos** (de Producto hasta Mundo Conectado). Por su parte, **IEC 61499** permite programar bloques de función distribuidos basados en eventos para control industrial descentralizado (por ejemplo, una estación clasificadora autónoma que ante el evento `QR_Leido` decide el desvío físico y notifica al API REST de EcoRAEE).

---

### Tema 2.1 – 2.2: Frameworks TOGAF vs. Zachman

**P7. ¿Por qué usaron TOGAF como marco principal en lugar de limitarse al Zachman Framework? ¿Son excluyentes?**  
> **Respuesta Modelo:**  
> No son excluyentes, son complementarios: **Zachman** es una **ontología / taxonomía** (matriz $6 \times 6$ de Qué, Cómo, Dónde, Quién, Cuándo, Por qué frente a distintas perspectivas), excelente para verificar que no falte ningún artefacto de análisis, pero **no dice qué pasos seguir** para transformar una organización. **TOGAF**, mediante el **ADM (Architecture Development Method)**, sí provee un proceso paso a paso (Preliminar, Visión A, Negocio B, Sistemas de Información C, Tecnología D, Oportunidades y Soluciones E, Planificación de Migración F, Gobierno G y Gestión de Cambios H) que nos permitió ir del diagnóstico `AS-IS` al prototipo `TO-BE` desplegado en AWS.

**P8. Mapee brevemente los artefactos de EcoRAEE Cloud en las 6 columnas de Zachman (What, How, Where, Who, When, Why).**  
> **Respuesta Modelo:**  
> * **What (Datos):** Modelo EER y objetos de información `D3` (`OI-01` a `OI-10`, 30 tablas nucleares).  
> * **How (Procesos/Función):** Diagrama BPMN `D2` y endpoints de la API REST FastAPI.  
> * **Where (Red/Ubicación):** Diagrama de centros físicos (`MATRIZ`, `GRANADOS`, `LAB-300`), grafo $G=(V,E)$ y arquitectura VPC en AWS (`D5`).  
> * **Who (Actores):** Matriz de actores y roles RBAC (`ROL_ADMIN`, `ROL_OPERADOR`, `ROL_TECNICO`, `ROL_LOGISTICA`, `ROL_AUDITOR`).  
> * **When (Tiempo/Eventos):** Ciclo de vida `HISTORIAL_ESTADO` (orden parcial temporal con `fecha_inicio` y `fecha_fin`) y eventos de triggers SQL.  
> * **Why (Motivación/Reglas):** Objetivos de economía circular, formalización lógica de reglas de negocio (`RN-01` a `RN-08`) y ADRs.

---

## UNIDAD 2: ARQUITECTURA DE NEGOCIO E INFORMACIÓN (SEMANAS 6–8)

### Tema 1: Business Architecture & BPMN

**P9. ¿Qué componentes conforman su Arquitectura de Negocio en EcoRAEE y cómo se alinean estratégicamente con la tecnología?**  
> **Respuesta Modelo:**  
> Se compone de: 1) **Actores y Propuesta de Valor** (economía circular con trazabilidad auditable), 2) **Mapa de Capacidades (`D1`)** con 10 capacidades (`CAP-01` a `CAP-10`), 3) **Procesos de Negocio en BPMN 2.0 (`D2`)** y 4) **Reglas de Negocio (`RN-01` a `RN-08`)**. Se alinea estratégicamente con la tecnología porque cada capacidad de negocio exige un servicio de aplicación específico (ej. *CAP-05 Evaluación Técnica* $\to$ `POST /evaluations` + validación `RN-04`; *CAP-07 Optimización Logística* $\to$ `GET /network/optimize-flow`).

**P10. En el modelado BPMN (`D2_Proceso_Principal_TO-BE.bpmn`), explique el uso de Pools, Lanes (Carriles), Eventos y Compuertas XOR.**  
> **Respuesta Modelo:**  
> Usamos un **Pool** para el ecosistema EcoRAEE dividido en **5 Lanes/Carriles** por responsabilidad (Generador, Operador de Centro, Técnico Evaluador, Coordinador Logístico, Gestor/Beneficiario), cumpliendo separación de funciones. El flujo inicia con un **Evento de Inicio** (solicitud de recolección/entrega), avanza por **Tareas** secuenciales hasta llegar a las **3 Compuertas Exclusivas (XOR)** donde solo una rama puede tomarse tras la evaluación técnica (`REUTILIZABLE`/`REPARABLE` vs `RECICLABLE` vs `NO_RECUPERABLE`), finalizando en un **Evento de Fin** (`TRAZABILIDAD_CERRADA` tras confirmar destino y evidencia S3).

---

### Tema 2: Information Architecture & Data Governance

**P11. ¿Qué diferencia hay entre Arquitectura de Información y simplemente "crear tablas en una base de datos"?**  
> **Respuesta Modelo:**  
> Crear tablas es diseño físico de persistencia; la **Arquitectura de Información** define los **dominios de datos maestros**, **propietarios de datos (Data Owners)**, **calidad, seguridad, retención y flujo end-to-end** antes de elegir el motor SQL. En `D3` definimos 10 Objetos de Información (`OI-01` a `OI-10`), establecimos quién puede crear o modificar cada dato (principio de mínimo privilegio), definimos la retención histórica inmutable (baja lógica en lugar de borrado) y garantizamos cumplimiento ético (`RNF-10`: minimización de datos personales).

**P12. Recordando el caso de gobierno de datos y metadatos (ISO/IEC 11179) e integración IT/OT, ¿cómo garantizan la integridad semántica de los datos entre el frontend, la API, SQL Server y PostgreSQL RDS?**  
> **Respuesta Modelo:**  
> Mediante un **Diccionario de Datos Canónico** y esquemas estrictos de contratos de datos (`backend/app/schemas/dtos.py` con Pydantic V2). Todos los estados, categorías y clasificaciones tienen códigos canónicos normalizados y reglas `CHECK` consistentes entre el modelo EER, los scripts DDL T-SQL y las migraciones de PostgreSQL/SQLite (`AdaptableCursor`). Además, las claves identificadoras (`codigo_qr`, `id_dispositivo`) actúan como puente único evitando duplicidad o ambigüedad semántica en los reportes.

**P13. ¿Qué consideraciones de Arquitectura de Información aplican si un dispositivo pasa de estar "En Inventario" a "Transferido a Reciclaje" (Consistencia y Retención)?**  
> **Respuesta Modelo:**  
> Aplicamos **trazabilidad histórica sin sobrescritura**: el registro en `INVENTARIO` actualiza atómicamente su ubicación mediante transacción (`RN-06` / `SP_TRANSFERIR_DISPOSITIVO`), mientras `HISTORIAL_ESTADO` cierra el intervalo previo (`fecha_fin = NOW()`) e inserta una nueva secuencia con usuario responsable y evidencia obligatoria en S3 (`RN-03`). La información histórica se retiene indefinidamente para auditorías ambientales.

---

## UNIDAD 3: ARQUITECTURA DE APLICACIONES Y TECNOLÓGICA (SEMANAS 9–11)

### Tema 1: Application Architecture (Monolito vs Microservicios y Principios)

**P14. Dilema Arquitectónico Clásico: ¿Por qué implementaron EcoRAEE Cloud como un "Monolito Modular" en FastAPI en lugar de dividirlo en 5 microservicios independientes (Docker/Kubernetes)?**  
> **Respuesta Modelo:**  
> Esta es una decisión consciente guiada por el contexto del negocio y costo cero (`RNF-08`):
> * **Por qué NO microservicios distribuidos aún:** Dividir en 5 microservicios implicaría latencia de red entre servicios, complejidad de transacciones distribuidas (Patrón Saga en lugar de transacciones ACID locales), orquestadores pesados (EKS/ECS) y costos de nube fuera de Free Tier, además de sobreingeniería para un equipo de 3 desarrolladores (*Conway's Law* y *YAGNI*).
> * **Por qué Monolito Modular en FastAPI (`D4`):** Separamos lógicamente la aplicación en módulos desacoplados con fronteras claras (`routers/auth.py`, `routers/devices.py`, `routers/evidences.py`, `routers/network.py` y `algorithms/edmonds_karp.py`). Esto nos da simplicidad de despliegue (un solo proceso bajo PM2 y transacciones ACID directas en RDS), pero si en el futuro el módulo matemático o de evidencias requiere escalar por separado, ya está desacoplado para extraerse como microservicio o AWS Lambda sin reescribir el núcleo.

**P15. ¿Qué principios de Arquitectura de Software aplicaron en su backend y frontend?**  
> **Respuesta Modelo:**  
> * **Separación de Responsabilidades (SoC):** Routers HTTP (`routers/`), validación de contratos (`schemas/dtos.py`), persistencia (`database.py`), seguridad (`security.py`) y lógica matemática pura (`edmonds_karp.py`) en capas independientes.
> * **Contrato API First & RESTful:** Endpoints orientados a recursos (`/devices/id/{id}`, `/devices/{qr}/traceability`), códigos HTTP semánticos (`201 Created` + cabecera `Location`, `204 No Content`, `409 Conflict`, `422 Unprocessable Content`) y paginación estructurada.
> * **Tolerancia a Fallos y Desacoplamiento Cliente-Servidor:** El frontend SPA Vanilla detecta disponibilidad de API (`/health`), maneja contenido mixto y desacopla la URL base de forma dinámica (`resolveApiBaseUrl()`).

---

### Tema 2: Technological Architecture, Cloud & Cybersecurity (IT vs OT)

**P16. En ciberseguridad de infraestructura tecnológica, ¿cómo cambia la prioridad entre entornos empresariales (IT) y entornos industriales (OT)?**  
> **Respuesta Modelo:**  
> En **entornos IT** (como nuestra API Web y BD RDS), la prioridad sigue la tríada **C-I-A** (**Confidencialidad** primero: cifrado, tokens JWT, RBAC, S3 privado con Presigned URLs, seguido de Integridad y Disponibilidad).  
> En **entornos industriales OT** (sensores, PLCs, líneas automatizadas), la tríada se invierte a **A-I-C** (**Disponibilidad y Seguridad Física/Safety** primero): un reinicio automático de parcheo o un escaneo agresivo de red puede congelar un PLC en plena operación física. Por eso los entornos industriales requieren segmentación estricta (DMZ industrial / Modelo Purdue) y ventanas controladas de mantenimiento.

**P17. ¿Cómo aplican la defensa en profundidad (Defense in Depth) en su infraestructura tecnológica en AWS?**  
> **Respuesta Modelo:**  
> Aplicamos múltiples capas de seguridad independientes:
> 1. **Capa Perimetral y de Red (VPC):** RDS aislado en subredes privadas sin IP pública (`PubliclyAccessible: false`).
> 2. **Capa de Firewall (Security Groups encadenados):** `DatabaseSecurityGroup` solo acepta tráfico al puerto `5432` proveniente del `BackendSecurityGroup`.
> 3. **Capa de Identidad Cloud (IAM):** Service Role con mínimo privilegio en EC2 sin llaves secretas en el código ni en Git.
> 4. **Capa de Almacenamiento (S3):** Bloqueo público total + versionamiento + Presigned URLs temporales (1 hora).
> 5. **Capa de Aplicación (RBAC & JWT):** Autenticación Bearer JWT con hash + `RoleChecker` verificando permisos por endpoint.

**P18. ¿Qué es ArchiMate y cómo se diferencia o complementa con TOGAF y BPMN en herramientas de Arquitectura?**  
> **Respuesta Modelo:**  
> **TOGAF** es el *método/proceso* (el qué hacer), **BPMN** es el lenguaje detallado para *flujos de procesos de negocio*, y **ArchiMate** (también de The Open Group) es el lenguaje de modelado visual estándar para representar *todas las capas de la arquitectura empresarial* (Motivación, Estrategia, Negocio, Aplicación, Tecnología e Implementación/Migración) en diagramas trazables entre sí. En nuestro proyecto utilizamos diagramas `D1` a `D6` alineados a esas mismas capas y mantenemos equivalencia editable en Mermaid y BPMN 2.0.

**P19. ¿Por qué la Infraestructura como Código (`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`) y herramientas ágiles como PM2 representan la evolución moderna ("Agile Architecture Revolution")?**  
> **Respuesta Modelo:**  
> Porque eliminan el "efecto caja negra" manual (*ClickOps*). Con CloudFormation definimos redes, subredes, RDS, S3 e IAM en código declarativo versionado en Git (reproducibilidad `RNF-09` / `CP-12`), y con **PM2** + **GitHub Actions (`.github/workflows/ci.yml`)** automatizamos pruebas (`16/16 PASS`) y reinicios limpios en producción, permitiendo evolucionar la arquitectura en iteraciones rápidas sin perder gobierno ni estabilidad.

---

## UNIDAD 4: GOBIERNO, GESTIÓN DEL CAMBIO Y TENDENCIAS FUTURAS (SEMANAS 12–16)

### Tema 1: Governance, Change Management & Monitoring

**P20. ¿Qué estructura de Gobierno de Arquitectura proponen para EcoRAEE Cloud y cómo opera el Architecture Review Board (ARB)?**  
> **Respuesta Modelo:**  
> Proponemos un gobierno ligero basado en:
> * **Principios Arquitectónicos** (Costo cero Free Tier, Mínimo Privilegio, Trazabilidad Inmutable, No Datos Personales).
> * **Comité ARB (Architecture Review Board):** Evalúa toda solicitud de cambio estructural, excepción o riesgo (por ej. aprobar pasar de SQLAlchemy a adaptador nativo, o resolver cómo manejar Mixed Content entre S3 y EC2).
> * **Instrumento de Registro:** Los **Architecture Decision Records (ADRs 001–005)** y las **Pruebas Automatizadas en CI (`ci.yml`)** que bloquean código que rompa contratos REST o reglas de negocio.

**P21. Dilema de Gestión del Cambio Organizacional (Change Management): Los técnicos del taller y operadores de acopio están acostumbrados a usar Excel y WhatsApp, y se resisten a usar la plataforma porque "tomar foto obligatoria en S3 los hace más lentos". ¿Cómo gestionan este cambio?**  
> **Respuesta Modelo:**  
> Aplicando un enfoque estructurado (modelo **ADKAR** / gestión del cambio):
> 1. **Awareness & Desire:** Explicar que la foto protege legalmente al propio operador ante acusaciones de pérdida o daño previo de equipos (*no es vigilancia punitiva, es respaldo de custodia*).
> 2. **Knowledge & Ability (Diseño UX):** Reducir la fricción técnica: en la UI agregamos autocompletado (`<datalist>`) en categoría y modelo para no digitar todo, acceso rápido por QR y mensajes claros.
> 3. **Reinforcement:** Mostrar métricas en el dashboard donde el esfuerzo de registro se traduce en certificados automáticos imprimibles que antes les tomaba horas redactar manualmente.

**P22. ¿Cómo realizan el monitoreo, evaluación y mejora continua (`Monitoring & Continuous Improvement`) sobre la arquitectura desplegada?**  
> **Respuesta Modelo:**  
> A través de 4 mecanismos integrados:
> 1. **Salud en Tiempo Real:** Endpoint `/health` verificado por el frontend cada sesión y alertas proactivas en UI.
> 2. **Gestión de Procesos en Producción:** `pm2 status` y `pm2 logs ecoraee` en la instancia EC2 para detectar consumo de memoria/CPU o excepciones al instante.
> 3. **Observabilidad Cloud:** Permisos hacia Amazon CloudWatch Logs (`/aws/ecoraee/*`) definidos en el rol IAM.
> 4. **Auditoría en Base de Datos y Mejora Continua:** Tabla `AUDITORIA` + vista `VW_INVENTARIO_CENTRO_ESTADO` + bitácora documentada de errores y remediaciones (`HISTORIAL_CAMBIOS_Y_ERRORES.md`).

---

### Tema 2: Tendencias Futuras (IA/ML, Big Data, Edge Computing y Green IT) + Hoja de Ruta

**P23. ¿Cómo impactarían la Inteligencia Artificial y el Machine Learning en la evolución futura (Roadmap) de EcoRAEE Cloud?**  
> **Respuesta Modelo:**  
> Hoy almacenamos fotografías obligatorias en **Amazon S3** por cada dispositivo. En la siguiente fase del *Roadmap*:
> 1. **Visión por Computadora (ML):** Un modelo entrenado sobre las fotos históricas de S3 podría pre-clasificar automáticamente categoría, marca, modelo y daño físico visible (pantalla rota, chasis golpeado) al momento de tomar la foto, asistiendo al técnico evaluador.
> 2. **Predicción de Demanda (Series Temporales):** Predecir picos de generación de RAEE por semestre académico para ajustar dinámicamente las capacidades del algoritmo **Edmonds-Karp** antes de que ocurran cuellos de botella.

**P24. ¿Qué papel jugaría el Big Data si EcoRAEE escalara de un campus universitario a nivel nacional (todos los municipios del Ecuador)?**  
> **Respuesta Modelo:**  
> La base transaccional RDS (`OLTP`) mantendría el registro operativo diario, mientras un pipeline ETL enviaría eventos históricos, telemetría de rutas, volúmenes de metales recuperados y logs hacia un **Data Lake en Amazon S3 + Data Warehouse analítico (`OLAP`)**. Esto permitiría análisis masivo de obsolescencia tecnológica por fabricante, trazabilidad estadística de recuperación de tierras raras y generación automática de reportes regulatorios nacionales (MAATE).

**P25. ¿Cómo se relaciona Edge Computing con la Arquitectura Empresarial de EcoRAEE en centros de acopio rurales o con conectividad intermitente?**  
> **Respuesta Modelo:**  
> En zonas rurales o bodegas subterráneas con Internet inestable, depender 100% de la nube en cada clic detiene la recepción. Aplicando **Edge Computing**, un nodo local (ej. mini-servidor o gateway en el centro de acopio) procesaría localmente la lectura QR, la compresión de fotografías y la validación preliminar de reglas (`RN-01`, `RN-04`), sincronizando en lote (*store-and-forward*) hacia AWS EC2/RDS cuando recupere conectividad. De hecho, nuestro frontend ya implementa una semilla de esta resiliencia mediante su caché/fallback local en navegador cuando la API no responde.

**P26. ¿Cómo demuestra que EcoRAEE Cloud aplica el principio de Sostenibilidad y Green IT desde su propia arquitectura tecnológica?**  
> **Respuesta Modelo:**  
> Aplicamos **Green IT** en dos niveles:
> 1. **Green *by* IT (Propósito del sistema):** Optimiza rutas y maximiza la reutilización/reacondicionamiento ($3,100\text{ kg/sem}$), evitando contaminación tóxica y reduciendo emisiones de $\text{CO}_2\text{e}$ al extender la vida útil de computadores.
> 2. **Green *in* IT (Eficiencia del propio software):** En lugar de aprovisionar clústeres sobredimensionados que desperdician energía y dinero, ejecutamos un backend ligero en FastAPI sobre una sola instancia `t3.micro` (arquitectura Burstable de bajo consumo), un frontend SPA Vanilla sin frameworks pesados (`0 build overhead`) y **zero idle resources** (sin NAT Gateways ociosos), logrando máxima eficiencia computacional con mínimo impacto energético y costo **\$0.00 USD/mes**.

**P27. Pregunta de Cierre (Semana 16 — Hoja de Ruta y Defensa): Si el Rector o el Comité Directivo aprueba pasar EcoRAEE Cloud a fase institucional completa mañana, ¿cuál es su Hoja de Ruta (Roadmap) en 3 horizontes?**  
> **Respuesta Modelo:**  
> * **Corto Plazo (Mes 1–2 — Consolidación Producción):** Configurar dominio institucional con certificado SSL/TLS mediante ALB o CloudFront + Nginx frente a EC2 (eliminando por completo el riesgo de Mixed Content en HTTP), habilitar backups automáticos verificados en RDS y capacitación a operadores en campus Matriz y Granados.
> * **Mediano Plazo (Mes 3–6 — Escalamiento y Observabilidad):** Alta disponibilidad Multi-AZ en EC2 + RDS, dashboards de alarmas activas en CloudWatch, integración con escáneres móviles de bodega y pruebas de carga (`RNF-01`).
> * **Largo Plazo (Mes 6–12 — Ecosistema Inteligente e Industrial):** Despliegue de Edge Gateways en puntos externos, modelos de IA sobre S3 para clasificación visual asistida e integración API con gestores certificados por el Ministerio del Ambiente a nivel ciudad.
