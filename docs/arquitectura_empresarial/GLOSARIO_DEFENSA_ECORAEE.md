# Glosario y fichas de estudio de EcoRAEE

Aplica estos conceptos en el [simulacro por unidades](ESTUDIO_POR_UNIDADES.md).

Estudia una fila por vez. Tapa la última columna y explica de memoria qué falla, a quién afecta, qué cambia y cómo se comprobaría. Los códigos y asociaciones provienen de los entregables AEI-02 y AEI-03. La [guía de defensa](GUIA_DEFENSA_ECORAEE.md) explica sus límites frente al software actual.

## Cada objetivo, problema y principio asociado

| Objetivo de Negocio (OBJ-) | Problema Asociado (P-) | Principio Aplicable (PA-) | Orientación / Decisión General Esperada en el TO-BE |
| --- | --- | --- | --- |
| OBJ-01: Garantizar la trazabilidad de extremo a extremo de los dispositivos en todas las etapas del ciclo de vida dentro del centro de acopio universitario. | P-01 (Pérdida de trazabilidad del dispositivo) | PA-02: Trazabilidad de Extremo a Extremo PA-07: Seguridad y Ética Circular | Asignar un identificador único (código QR) a cada dispositivo desde su recepción y registrar toda transición de estado, custodio y ubicación en una línea de tiempo inmutable hasta la confirmación certificada de su destino final (RA-01, RN-01, RN-08). |
| OBJ-02: Eliminar la redundancia e inconsistencia de datos entre los registros de recepción, evaluación técnica e inventario. | P-02 (Redundancia e inconsistencia de datos) | PA-01: Dato Único y Confiable (Single Source of Truth) | Centralizar la información de actores, lotes, dispositivos, diagnósticos, inventario y transferencias en una única base de datos relacional normalizada con restricciones de unicidad e integridad referencial (RA-02). |
| OBJ-03: Mejorar el control, la visibilidad y la exactitud del inventario de equipos almacenados y de las capacidades de transferencia en la red. | P-03 (Control deficiente de inventario y desincronización) | PA-01: Dato Único y Confiable PA-05: Integración Guiada por el Proceso PA-07: Capacidad de Red | Implementar actualizaciones transaccionales atómicas de stock y ubicación en estantería (RN-06), articuladas con un módulo de análisis de flujo máximo y corte mínimo para dimensionar la capacidad real de transporte entre nodos (RA-03, RN-05). |
| OBJ-04: Minimizar la carga administrativa manual y los tiempos de ciclo asociados al registro de ingreso, triaje y actualización de expedientes. | P-04 (Alta sobrecarga operativa manual) | PA-03: Captura en el Origen PA-05: Integración Guiada por el Proceso | Sustituir los formularios en papel y la redigitación en hojas de cálculo por interfaces web accesibles por rol que capturan los datos en el punto de origen y propagan el estado automáticamente hacia evaluación, bodega y logística (RA-04). |
| OBJ-05: Centralizar y agilizar la organización, el resguardo seguro y la recuperación de evidencias diagnósticas y documentos de cumplimiento. | P-05 (Dificultad para ubicar evidencias y pistas de auditoría) | PA-04: Evidencia Vinculada PA-06: Continuidad y Protección PA-07: Mínimo Privilegio | Almacenar las fotografías técnicas, manifiestos y certificados de disposición en un repositorio cloud de objetos privado, vinculados directamente al identificador del dispositivo y accesibles solo mediante permisos por rol (RA-05, RA-07, RN-03, RN-07). |
| OBJ-06: Proveer indicadores ejecutivos confiables en tiempo real para habilitar una gobernanza basada en datos sobre la gestión institucional de RAEE. | P-06 (Toma de decisiones ejecutivas obstaculizada) | PA-01: Dato Único y Confiable PA-05: Integración Guiada por el Proceso | Automatizar la agregación de métricas de tonelaje captado, tasas de reutilización/reparación/reciclaje, porcentaje de trazabilidad cerrada y cuellos de botella logísticos en un panel ejecutivo alimentado por datos transaccionales validados (RA-06). |

## Cada brecha y su criterio de comparación

| ID Brecha | Dominio | Situación AS-IS (Estado Actual) | Estado TO-BE (Estado Futuro) | Brecha / Cambio Estructural Necesario | Requisito Justificador | Prioridad |
| --- | --- | --- | --- | --- | --- | --- |
| B-01 | Negocio (Procesos y Custodia) | Recepción, diagnóstico, bodega y despacho ejecutados con pasos manuales variables, criterios aislados por operador y sin validación formal de destinos ni de capacidades de ruta (H-01, P-01, P-04). | Proceso BPMN estandarizado de extremo a extremo con etiquetado QR en origen, diagnóstico exclusivo por rol autorizado (RN-02), bloqueo ético de donación de chatarra (RN-04) y cierre verificado (RN-08). | Carencia de procedimientos operativos normalizados, de reglas de transición formalizadas y de controles de responsabilidad por rol a lo largo del ciclo de vida del dispositivo. | RA-01, RA-04 | Alta |
| B-02 | Información (Datos y Trazabilidad) | Datos de lotes, dispositivos, evaluaciones, saldos de bodega y manifiestos duplicados y fragmentados en múltiples hojas de Excel locales y actas en papel sin vínculo relacional (H-02, P-02, P-03). | Modelo de información unificado con diez objetos gobernados bajo una fuente única de verdad (PA-01), historial inmutable de estados (OI-05) y exclusión física atómica de inventario (OI-06). | Inexistencia de un catálogo y repositorio de datos centralizado, normalizado y con reglas de integridad que sincronice el estado, la ubicación y el historial único de cada activo. | RA-01, RA-02, RA-03 | Alta |
| B-03 | Información (Evidencias y Métricas) | Fotografías diagnósticas guardadas en teléfonos personales o carpetas sueltas sin indexar, y reportes ejecutivos armados manualmente consolidando hojas dispersas (H-02, H-04, P-05, P-06). | Evidencias digitales (OI-07) vinculadas obligatoriamente al código QR del dispositivo y a cada transferencia, e indicadores ejecutivos (OI-10) agregados automáticamente desde datos validados. | Falta de indexación relacional entre los archivos de evidencia y las transacciones operativas, así como ausencia de estructuras de datos analíticas para el cálculo automático de KPIs. | RA-05, RA-06 | Alta |
| B-04 | Aplicaciones (Sistemas e Integración) | Uso de herramientas ofimáticas desconectadas (MS Excel, correo electrónico, carpetas en red local y WhatsApp) sin intercambio automático de datos ni validación de reglas (H-03, P-01, P-02, P-04). | Plataforma modular EcoRAEE Cloud compuesta por un Portal Web SPA accesible y ocho módulos lógicos integrados (MOD-01 a MOD-08), incluyendo el servicio de evidencias y los reportes en línea. | Ausencia de módulos aplicativos integrados que automaticen la captura en origen, el flujo entre etapas, el control de acceso por rol y la consulta inmediata de trazabilidad. | RA-03, RA-04, RA-05, RA-06 | Alta |
| B-05 | Negocio / Aplicaciones (Capacidad de Red) | Las transferencias hacia reacondicionadores, recicladores o beneficiarios se coordinan por correo sin conocer la capacidad máxima de las rutas ni los cuellos de botella logísticos (P-03, P-06). | Capacidad incorporada CAP-09 y módulo lógico MOD-07 que modelan la red como un grafo dirigido G=(V,E) y ejecutan el algoritmo de flujo máximo y corte mínimo en distintos escenarios. | Inexistencia de un mecanismo analítico y algorítmico que evalúe capacidades de transporte por arista (RN-05) e identifique cuellos de botella antes de autorizar despachos. | RA-03, RA-06 | Media |
| B-06 | Tecnología (Infraestructura y Seguridad Cloud) | Operación alojada en PCs de escritorio locales, teléfonos privados y servidor NAS local sin replicación externa, sin copias de seguridad automáticas ni control de acceso homogéneo (H-04, P-05). | Infraestructura cloud en AWS (TEC-01 a TEC-07) con VPC segmentada en subredes públicas/privadas, base transaccional RDS aislada, bucket S3 privado, roles IAM de mínimo privilegio y monitoreo en CloudWatch. | Falta de una infraestructura cloud centralizada y resiliente con aislamiento de red, almacenamiento seguro de objetos, gobierno de identidad (RBAC/IAM) y observabilidad continua. | RA-02, RA-05, RA-07 | Alta |

## Cada iniciativa y su prioridad

| ID iniciativa | Brecha B- | Iniciativa | Impacto | Esfuerzo | Prioridad |
| --- | --- | --- | --- | --- | --- |
| INI-06 | B-06 (Tecnología) | Despliegue de infraestructura cloud segura, resiliente y con mínimo privilegio (VPC, RDS privada, S3 privado, IAM y Nginx HTTPS) | Alto | Medio | 1 · Crítica (Habilitador base) |
| INI-02 | B-02 (Información) | Unificación del modelo de datos y gobierno de trazabilidad transaccional (migración de 11 tablas MVP al esquema canónico con FK e historial inmutable) | Alto | Medio-Alto | 2 · Crítica (Fuente única) |
| INI-01 | B-01 (Negocio) | Estandarización y formalización del proceso circular RAEE (flujo BPMN D2, etiquetado QR, roles RBAC y reglas RN-01..RN-08) | Alto | Bajo-Medio | 3 · Alta (Gobierno operativo) |
| INI-04 | B-04 (Aplicaciones) | Integración modular completa de la plataforma EcoRAEE Cloud (SPA + API REST incluyendo endpoints reales de transferencias/movimientos y bodega 1:1) | Alto | Alto | 4 · Alta (Cierre funcional) |
| INI-03 | B-03 (Información) | Digitalización vinculada de evidencias S3 (SHA-256/RBAC) y automatización de KPIs ejecutivos reales desde BD (sin valores fijos) | Alto | Medio | 5 · Alta (Auditoría y analítica) |
| INI-05 | B-05 (Negocio / Apps) | Conexión dinámica del motor matemático Edmonds-Karp (CAP-09 / MOD-07) a tablas nodo_red/arista_red en RDS | Medio-Alto | Bajo-Medio | 6 · Media (Optimización) |

## Decisiones formales del expediente AEI-03

### Adopción de adaptador SQL nativo dual (sqlite3 / psycopg2) sin ORM y delimitación de 11 tablas MVP frente a 51 tablas académicas · Estado: Aprobada e implementada en MVP (ADR-001).

| Campo | Desarrollo del equipo |
| --- | --- |
| Decisión / estado | Adopción de adaptador SQL nativo dual (sqlite3 / psycopg2) sin ORM y delimitación de 11 tablas MVP frente a 51 tablas académicas · Estado: Aprobada e implementada en MVP (ADR-001). |
| Contexto y problema | El proyecto requería soportar pruebas locales rápidas y despliegue en Amazon RDS PostgreSQL dentro del Free Tier ($0/mes). SQLAlchemy presentaba fallos al recuperar lastrowid frente a RETURNING en PostgreSQL (Error 04), y el DDL académico completo (51 tablas) superaba las entidades operadas por la API (11 tablas), generando riesgo de incoherencia documental. |
| Alternativas consideradas | 1) Mantener SQLAlchemy ORM con dialectos personalizados; 2) Exigir PostgreSQL local mediante Docker para todo desarrollador; 3) Implementar adaptador SQL nativo dual (AdaptableConnection/AdaptableCursor) con matriz de correspondencia explícita. |
| Decisión adoptada | Se eliminó SQLAlchemy y se implementó database.py con soporte nativo para SQLite (PRAGMA foreign_keys=ON) y PostgreSQL (psycopg2), formalizando en MATRIZ_CORRESPONDENCIA_DATOS.md qué 11 tablas están en el MVP y cuáles 40 permanecen como modelo académico futuro. |
| Justificación de negocio | Permite arranque local en < 1 s, reduce consumo de memoria en instancias Free Tier y evita presentar ante la institución funcionalidades no implementadas como si estuvieran en producción. |
| Consecuencias / riesgos | Positiva: Cero fricción de claves autoincrementales entre motores. Riesgo/deuda: Requiere mantener paridad SQL manual entre SQLite/PostgreSQL y sustituir init_db() por migraciones versionadas antes de activar las tablas restantes (ej. movimiento). |

### Almacenamiento privado de evidencias digitales en Amazon S3 con validación previa, tabla relacional evidencia y URLs prefirmadas · Estado: Aprobada e implementada en código (ADR-002 + remediación C-06).

| Campo | Desarrollo del equipo |
| --- | --- |
| Decisión / estado | Almacenamiento privado de evidencias digitales en Amazon S3 con validación previa, tabla relacional evidencia y URLs prefirmadas · Estado: Aprobada e implementada en código (ADR-002 + remediación C-06). |
| Contexto y problema | En el AS-IS, las fotografías diagnósticas residían en teléfonos personales sin indexación (P-05). Guardar imágenes binarias en RDS degrada el rendimiento, y la primera versión del endpoint /evidences carecía de tabla relacional, límites de tamaño, validación MIME y RBAC estricto. |
| Alternativas consideradas | 1) Guardar archivos como BLOB en PostgreSQL RDS; 2) Almacenarlos en el disco local de EC2; 3) Desacoplar binarios en bucket privado S3 con metadatos y hash SHA-256 en BD. |
| Decisión adoptada | Se implementó el router evidences.py exigiendo RBAC (RoleChecker), allowlist de MIME/extensión (JPG, PNG, WEBP, PDF), límite de 5 MB, clave UUID segura, registro de hash SHA-256 en la tabla evidencia y lectura exclusiva vía URLs prefirmadas (3600 s). |
| Justificación de negocio | Asegura cadena de custodia auditable desde la recepción (OBJ-05), protege la privacidad (PA-07) y aprovecha los 5 GB gratuitos de Amazon S3 sin saturar la base transaccional. |
| Consecuencias / riesgos | Positiva: Trazabilidad e integridad criptográfica por archivo. Riesgo: Exige unificar S3_BUCKET_NAME entre backend, frontend e IaC (Hallazgo A-03) y validar la carga E2E contra el bucket real tras el endurecimiento. |

### Integración del motor Edmonds-Karp en FastAPI y endurecimiento de transporte HTTPS (Nginx) y autenticación bcrypt · Estado: Aprobada (Edmonds-Karp y bcrypt implementados; Nginx HTTPS como plantilla pendiente de dominio).

| Campo | Desarrollo del equipo |
| --- | --- |
| Decisión / estado | Integración del motor Edmonds-Karp en FastAPI y endurecimiento de transporte HTTPS (Nginx) y autenticación bcrypt · Estado: Aprobada (Edmonds-Karp y bcrypt implementados; Nginx HTTPS como plantilla pendiente de dominio). |
| Contexto y problema | El sistema debía detectar cuellos de botella logísticos semanales (CAP-09, RN-05) con latencia mínima. Además, la auditoría reveló contraseñas demo en código, API expuesta por HTTP:8000 y bloqueo de Contenido Mixto desde S3 HTTPS (ADR-005). |
| Alternativas consideradas | 1) Desplegar el algoritmo en un microservicio aparte y contratar AWS ALB pago para TLS; 2) Ejecutar el grafo solo en scripts offline y mantener HTTP plano; 3) Integrar Edmonds-Karp en FastAPI + reverse proxy Nginx TLS en EC2 + bcrypt/CORS. |
| Decisión adoptada | Se integró EdmondsKarpFlowNetwork en GET /api/v1/network/optimize-flow, se endureció auth.py/security.py con bcrypt estricto y seed_dev.py separado, y se definió 04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf para terminar TLS en EC2 cerrando el puerto 8000 público. |
| Justificación de negocio | Brinda soporte cuantitativo inmediato (3,100 kg/sem base; 2,000 kg/sem contingencia) a costo $0/mes y elimina brechas críticas de seguridad antes de abrir el sistema a usuarios del campus. |
| Consecuencias / riesgos | Positiva: Latencia mínima y cero credenciales hardcodeadas. Riesgo: Mientras no exista la tabla arista_red en las 11 tablas MVP, network.py usa la topología estándar en código; además, HTTPS productivo requiere registrar un dominio real con certificado Let's Encrypt. |

## Vocabulario para responder sin memorizar frases

| Término | Significado aplicado a EcoRAEE |
|---|---|
| RAEE | Residuos de aparatos eléctricos y electrónicos. Un equipo retirado inicia un expediente de custodia. |
| AS-IS / TO-BE | Situación de partida y situación objetivo. La diferencia justifica el trabajo de transformación. |
| Problema / hallazgo | El problema explica el perjuicio. El hallazgo describe la evidencia observada que permite identificarlo. |
| Objetivo / requisito | El objetivo define un resultado de negocio. El requisito concreta una condición que la solución debe satisfacer. |
| Principio / regla de negocio | Un principio orienta varias decisiones, como capturar datos en origen. Una regla permite o prohíbe una operación determinada. |
| Capacidad / proceso | La capacidad expresa qué sabe hacer la organización. El proceso detalla quién hace qué y en qué orden. |
| Brecha / iniciativa | La brecha describe la distancia entre dos estados. La iniciativa organiza trabajo para reducirla. |
| Dominio / vista / interesado | El dominio agrupa aspectos de negocio, información, aplicaciones o tecnología. La vista responde a la preocupación de un interesado concreto. |
| TOGAF / ADM | Marco de arquitectura y método iterativo para pasar de la visión a la implementación gobernada. |
| BPMN / XOR | Notación de procesos y compuerta exclusiva que selecciona una salida según una condición. |
| Custodio / trazabilidad | Persona o unidad responsable del activo y posibilidad de reconstruir sus cambios con registros vinculados. |
| ARB / RFC / ADR | Comité que decide, solicitud que inicia la revisión y registro que explica la decisión y sus consecuencias. |
| Riesgo inherente / residual | Exposición antes del tratamiento y exposición que persiste tras evaluar la eficacia de los controles. |
| KPI / línea base / meta | Métrica, valor inicial comparable y resultado deseado. Una meta sin medición posterior sigue siendo una meta. |
| PK / FK / 3FN | Identidad de fila, referencia a otra relación y forma normal que controla dependencias entre atributos. |
| IAM / RBAC / JWT | Permisos sobre AWS, autorización por rol dentro de la aplicación y token firmado que transporta la identidad. |
| ALB / ECS / RDS | Enrutamiento HTTP por ruta, ejecución de tareas en contenedores y base relacional administrada. |
| S3 / CloudFront / URL prefirmada | Almacenamiento de objetos, distribución de contenido y enlace con permiso temporal sobre un objeto. |
| SQS / Lambda / DLQ | Cola de trabajo, función que procesa eventos y cola para mensajes que agotaron los reintentos configurados. |
| RPO / RTO | Pérdida de datos tolerable medida en tiempo y tiempo objetivo para recuperar el servicio. Requieren acuerdo y prueba. |
| Flujo máximo / corte mínimo | Mayor cantidad transportable entre origen y destino bajo las capacidades del grafo y partición que determina ese límite. |
| CSVLOD | Clasificación de artefactos por criterios, estándares, visiones, panoramas, esquemas y diseños. |
| Zachman | Matriz de perspectivas y preguntas sobre qué, cómo, dónde, quién, cuándo y por qué. |
| TI / OT | Tecnología de información y tecnología operacional que observa o controla procesos físicos. |
| ISA-95 / RAMI 4.0 / IEC 61499 | Integración entre empresa y operación, modelo industrial de tres ejes y bloques funcionales para control distribuido, respectivamente. |
| Pool / lane | Participante de una colaboración BPMN y carril que organiza responsabilidades dentro de un proceso. |
| ArchiMate | Lenguaje para representar relaciones entre negocio, aplicaciones y tecnología. |
| Cohesión / acoplamiento | Relación interna entre responsabilidades y dependencia entre componentes. Ejemplo de acoplamiento en EcoRAEE es el esquema compartido. |
| Idempotencia | Repetir una operación produce el mismo efecto previsto que ejecutarla una vez. Ayuda a procesar reintentos. |
| Cohorte | Conjunto de equipos que comparte un criterio de entrada y un periodo de observación para comparar resultados. |
| Edge computing | Procesamiento cerca del origen del dato, como un puesto de acopio con sincronización posterior. |
| Green IT | Gestión de la huella ambiental de los sistemas tecnológicos durante su ciclo de vida. |
