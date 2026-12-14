# Glosario y fichas de estudio de EcoRAEE

## Cómo leer las siglas desde cero

Busca una sigla con **Ctrl + F**. Para responder en clase, di primero el nombre en español, explica para qué sirve y termina con un ejemplo. Los nombres en inglés te ayudan a reconocer las letras en las diapositivas.

**Ejemplo oral.** «RAEE significa residuos de aparatos eléctricos y electrónicos. Cuando recibimos una computadora retirada, le asignamos un código QR para abrir su expediente. El código identifica el equipo. Para reconstruir quién lo recibió y qué pasó después consultamos su historial».

### Cómo descifrar los códigos de los entregables

El número identifica una ficha dentro de una categoría. No indica prioridad. En los nombres de archivo, AEI-02 corresponde a la entrega de diseño futuro y AEI-03 a la de hoja de ruta y gobierno.

| Código | Qué debes leer | Pregunta que ayuda a responder |
|---|---|---|
| H / P / OBJ | Hallazgo, problema y objetivo | ¿Qué observamos, qué perjuicio causa y qué queremos conseguir? |
| PA / RA / RN | Principio de arquitectura, requisito de arquitectura y regla de negocio | ¿Qué criterio guía, qué debe cumplir la solución y qué operación se permite? |
| CAP / PRC | Capacidad y proceso | ¿Qué sabe hacer la organización y qué pasos sigue? |
| OI / MOD / TEC | Objeto de información, módulo y componente tecnológico | ¿Qué información se usa, qué función la procesa y dónde se ejecuta? |
| B / INI / R | Brecha, iniciativa y riesgo | ¿Qué falta, qué trabajo lo corrige y qué podría salir mal? |
| D / G | Diagrama y compuerta de decisión | D2 de la segunda entrega muestra el proceso. G3 dentro de ese proceso evalúa el destino ético. |
| KPI | Key Performance Indicator, indicador clave de desempeño | ¿Cómo sabremos si mejoró el resultado? |

**Traduce esta cadena sin memorizar los números.** P-05 → OBJ-05 → B-03 → INI-03 → KPI-04. Cuesta encontrar fotografías. Queremos facilitar la auditoría. Falta vincular cada archivo con su equipo. La iniciativa organiza ese vínculo. El indicador mide qué proporción tiene evidencia válida. Esta es una de las rutas de P-05. La otra aborda seguridad mediante B-06 e INI-06.

**Instituciones.** La [memoria del proyecto](../memoria_tecnica/proyecto_integrador_ecoraee_master.md) utiliza UIDA para Universidad Internacional de América y UIDE para Universidad Internacional del Ecuador. ASU significa Arizona State University. Usa la denominación del caso cuando expliques los roles de UIDA.

### Semanas 1 a 5 · Fundamentos y marcos

| Sigla o expresión | Nombre y traducción | Cómo explicarlo con EcoRAEE |
|---|---|---|
| EA / AE | Enterprise Architecture, arquitectura empresarial | Conecta objetivos, responsables, información y tecnología para poder justificar el destino de un equipo. |
| AS-IS / TO-BE | As is, tal como está. To be, estado deseado | Pasamos de fotos dispersas a un expediente consultable. Son expresiones en inglés. |
| TOGAF | The Open Group Architecture Framework, marco de arquitectura de The Open Group | Ayuda a organizar el trabajo desde el diagnóstico hasta el gobierno del cambio. |
| ADM | Architecture Development Method, método de desarrollo de arquitectura | Es el método de TOGAF. En la fase B revisamos el proceso y en D la infraestructura que lo soporta. |
| CSVLOD | Considerations, Standards, Visions, Landscapes, Outlines, Designs | Criterios, estándares, visiones, panoramas, esquemas y diseños. Por ejemplo, dirección consulta la visión y desarrollo consulta el diseño. |
| TI / IT y OT | Tecnologías de la información, Information Technology. OT significa Operational Technology, tecnología operacional | El portal gestiona información. Una báscula industrial conectada sería un ejemplo de OT. |
| ISA-95 | International Society of Automation, Sociedad Internacional de Automatización. 95 identifica la familia de normas | Permite situar la operación de acopio y la planificación institucional en niveles distintos. |
| RAMI 4.0 | Reference Architectural Model Industrie 4.0, modelo de referencia de arquitectura para la industria 4.0 | Ayuda a estudiar una báscula según sus capas, jerarquía y ciclo de vida. |
| IEC 61499 | International Electrotechnical Commission, Comisión Electrotécnica Internacional. 61499 identifica la serie | Permite describir automatización distribuida con bloques funcionales. La báscula es un caso hipotético. |
| ISO / OMG | International Organization for Standardization, Organización Internacional de Normalización. Object Management Group, organización que mantiene BPMN | Para discutir riesgos usamos ISO 31000. Para dibujar el proceso consultamos la especificación de OMG. |

### Semanas 6 a 8 · Negocio e información

| Sigla | Nombre y traducción | Ejemplo |
|---|---|---|
| BA / IA | Business Architecture, arquitectura de negocio. Information Architecture, arquitectura de información | BA define quién recibe. IA define qué datos conservar. En la semana 14, IA también puede significar inteligencia artificial. |
| BPMN | Business Process Model and Notation, modelo y notación de procesos de negocio | Permite representar la recepción, el diagnóstico y las decisiones de destino. |
| XOR | Exclusive OR, o exclusiva | Si el diagnóstico obliga a elegir una sola ruta, se toma una salida. |
| QR / ID / UUID | Quick Response, respuesta rápida. Identifier, identificador. Universally Unique Identifier, identificador universalmente único | El QR de EcoRAEE contiene el enlace y el ID del equipo. El ID identifica un registro. Se necesita una sesión autorizada para ver el expediente. Un UUID es una opción para generar identificadores en distintas sedes. |
| BD / SGBD / RDBMS | Base de datos, sistema gestor de bases de datos y Relational Database Management System, gestor de bases de datos relacionales | PostgreSQL administra las tablas del expediente. |
| PK / FK | Primary Key, clave primaria. Foreign Key, clave foránea | La primera identifica un dispositivo. La segunda permite que una evidencia lo referencie. |
| 3FN / 3NF | Tercera forma normal, Third Normal Form | Evita, por ejemplo, repetir en cada equipo el nombre que depende del identificador de su centro. |
| SQL / DDL / DML | Structured Query Language, lenguaje de consulta estructurado. Data Definition Language define estructuras. Data Manipulation Language modifica datos | Crear una tabla usa DDL. Insertar un dispositivo usa DML. |
| ACID | Atomicity, Consistency, Isolation, Durability. Atomicidad, consistencia, aislamiento y durabilidad | Al mover un equipo, la salida y la entrada deben confirmarse juntas, respetar reglas, gestionar concurrencia y persistir tras confirmar. |
| ORM / BLOB | Object-Relational Mapping, mapeo entre objetos y tablas. Binary Large Object, objeto binario grande | Un ORM traduce operaciones a la base. EcoRAEE usa SQL directo y puede guardar la foto como archivo externo con su referencia en la base. |
| SHA-256 | Secure Hash Algorithm, algoritmo de resumen criptográfico de 256 bits | Permite comprobar si los bytes de una foto coinciden con una huella de confianza. |

### Semanas 9 a 11 · Aplicaciones y tecnología

| Sigla | Nombre y traducción | Ejemplo |
|---|---|---|
| AA / MVP | Application Architecture, arquitectura de aplicaciones. Minimum Viable Product, producto mínimo viable | La primera describe cómo colaboran los módulos. El segundo permite probar un flujo útil con alcance limitado. |
| UX / SPA | User Experience, experiencia de usuario. Single Page Application, aplicación de una sola página | Ver la foto antes de enviarla mejora la experiencia en el portal. |
| API / REST | Application Programming Interface, interfaz de programación de aplicaciones. Representational State Transfer, transferencia de estado representacional | La API define cómo pedir el expediente. REST es un estilo para organizar la interacción alrededor de recursos como dispositivos. |
| URL / HTTP / HTTPS / TLS | Uniform Resource Locator, dirección de un recurso. Hypertext Transfer Protocol, protocolo de transferencia de hipertexto. HTTPS es su variante segura mediante Transport Layer Security, seguridad de la capa de transporte | La dirección indica dónde pedir una foto. HTTPS protege el intercambio durante ese tramo. |
| CORS | Cross-Origin Resource Sharing, intercambio de recursos entre orígenes | Regula qué respuestas de otro origen puede leer el navegador. El servidor verifica además los permisos del usuario. |
| JWT / RBAC | JSON Web Token, token web con datos en formato JavaScript Object Notation. Role-Based Access Control, control de acceso basado en roles | El sistema verifica el token firmado y comprueba si el rol puede registrar una evaluación. |
| AWS / IAM | Amazon Web Services, servicios en la nube de Amazon. Identity and Access Management, gestión de identidades y accesos | IAM controla, por ejemplo, qué servicio puede escribir fotos en la nube. |
| VPC / AZ / VPN | Virtual Private Cloud, red privada virtual en la nube. Availability Zone, zona de disponibilidad. Virtual Private Network, red privada virtual | La VPC delimita la red. Una AZ es una ubicación aislada dentro de una región. Una VPN permitiría conectar una sede con la red. |
| EC2 / ECS / ECR | Elastic Compute Cloud, cómputo en servidores virtuales. Elastic Container Service, gestión de contenedores. Elastic Container Registry, repositorio de imágenes | El diseño previo usa EC2. La evolución propone almacenar imágenes en ECR y ejecutar las tareas de ECS con Fargate. |
| ALB / RDS / S3 | Application Load Balancer, balanceador de aplicaciones. Relational Database Service, servicio de bases relacionales. Simple Storage Service, almacenamiento de objetos | El balanceador dirige la petición, RDS conserva datos del equipo y S3 conserva la foto. |
| SQS / DLQ / SNS | Simple Queue Service, servicio de colas. Dead-Letter Queue, cola de mensajes fallidos. Simple Notification Service, servicio de notificaciones | Una cola entrega eventos a auditoría. Los fallos persistentes pueden ir a otra cola para revisión. SNS permite avisar a suscriptores. |
| NAS / OS / LTS / COTS | Network Attached Storage, almacenamiento en red. Operating System, sistema operativo. Long-Term Support, soporte prolongado. Commercial Off-The-Shelf, producto comercial listo para usar | Al revisar infraestructura, identifica dónde se guardan archivos, qué sistema los soporta, cuánto dura su mantenimiento y qué producto podría adquirirse. |

### Semanas 12 a 16 · Gobierno, riesgos y futuro

| Sigla | Nombre y traducción | Ejemplo |
|---|---|---|
| RFC / ARB / ADR | Request for Change, solicitud de cambio en este proceso. Architecture Review Board, comité de revisión de arquitectura. Architecture Decision Record, registro de decisión arquitectónica | Se solicita cambiar la infraestructura, el comité evalúa el impacto y el equipo documenta la decisión. |
| PR / CI / QA / E2E | Pull Request, solicitud de integración. Continuous Integration, integración continua. Quality Assurance, aseguramiento de calidad. End-to-End, de extremo a extremo | El equipo propone código, ejecuta pruebas automáticas y comprueba el recorrido completo de un QR. |
| SLA / RTO / RPO | Service Level Agreement, acuerdo de nivel de servicio. Recovery Time Objective, tiempo objetivo de recuperación. Recovery Point Objective, punto objetivo de recuperación | Ejemplo hipotético con caída a las 10:00. RTO de una hora exige volver a operar a más tardar a las 11:00. RPO de 15 minutos exige poder recuperar al menos hasta las 09:45. |
| AI / IA / ML | Artificial Intelligence, inteligencia artificial. Machine Learning, aprendizaje automático | Predecir llegadas con datos históricos sería un uso de ML. El cálculo actual de flujo máximo usa capacidades dadas. |
| Green IT | Green Information Technology, tecnologías de información sostenibles | Medir almacenamiento por expediente ayuda a evaluar el consumo de recursos de la plataforma. |
| Biomímesis o biomimética | En inglés, *biomimicry*. Consiste en estudiar cómo resuelve la naturaleza un problema y adaptar esa estrategia al diseño de una solución humana. | Inspirarse en el ciclo de nutrientes de un bosque para conectar piezas recuperadas con reparaciones que las necesitan. [Biomimicry Institute](https://biomimicry.org/inspiration/what-is-biomimicry/) |

**Palabras que puedes encontrar en las pruebas.** GET consulta un recurso. UNIQUE impide repetir un valor como el QR. RETURNING devuelve datos de una operación. PRAGMA permite consultar o ajustar opciones en SQLite. PM2 es el nombre del gestor de procesos de la versión histórica.

**Archivos de evidencia.** MIME significa Multipurpose Internet Mail Extensions y sirve para indicar el tipo de contenido. JPG es una extensión de JPEG, Joint Photographic Experts Group. PNG significa Portable Network Graphics. WebP es otro formato de imagen. PDF significa Portable Document Format. MB y GB indican tamaño en megabytes y gigabytes.

**Práctica sin mirar.** ¿Quién autoriza al técnico y quién permite al servicio guardar la foto? ¿Qué diferencia hay entre tiempo de recuperación y pérdida tolerable? ¿Qué documento abre un cambio y cuál explica la decisión? Respuestas para comprobarte al final del ensayo en las filas de RBAC e IAM, RTO y RPO, RFC y ADR.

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

## Conceptos para explicar el caso del cierre

| Término | Cómo explicarlo en la defensa |
|---|---|
| SoD · Segregation of Duties | Separación de funciones. El técnico emite el dictamen, administración o logística formaliza la entrega y auditoría revisa el expediente. |
| Evento de dominio | Hecho ya ocurrido. FINAL_DESTINATION_RECORDED comunica que se registró un destino. Una fotografía verificada acredita otro hecho. |
| Consistencia eventual | Los sistemas pueden reflejar un cambio en instantes distintos. Una diferencia sostenida exige investigar la entrega del evento. |
| Idempotencia | Repetir la misma operación conserva el efecto de negocio. Por ejemplo, un reintento con el mismo identificador y datos no debe duplicar el dictamen. |
| Conciliación | Comparar el destino, el evento y el informe del mismo equipo para identificar diferencias y documentar su resolución. |
| HTTP · Hypertext Transfer Protocol | Protocolo de transferencia de hipertexto. 200 indica una petición satisfactoria, 401 exige autenticación válida, 403 indica acceso denegado y 409 señala un conflicto con el estado actual. |

## Decisiones formales del expediente AEI-03

Los argumentos que siguen describen decisiones de su época. Para la versión modular cuenta 16 tablas en v005, con cuatro servicios y un tablero calculado desde los registros activos. El prototipo inicial operaba sobre 11 entidades. La [matriz de datos](../memoria_tecnica/MATRIZ_CORRESPONDENCIA_DATOS.md) distingue la versión modular del modelo académico de 51 tablas.

### Adopción de adaptador SQL nativo dual (sqlite3 / psycopg2) sin ORM y delimitación de 11 tablas MVP frente a 51 tablas académicas · Estado: Aprobada e implementada en MVP (ADR-001).

| Campo | Desarrollo del equipo |
| --- | --- |
| Decisión / estado | Adopción de adaptador SQL nativo dual (sqlite3 / psycopg2) sin ORM y delimitación de 11 tablas MVP frente a 51 tablas académicas · Estado: Aprobada e implementada en MVP (ADR-001). |
| Contexto y problema | El proyecto requería soportar pruebas locales rápidas y despliegue en Amazon RDS PostgreSQL dentro del Free Tier ($0/mes). SQLAlchemy presentaba fallos al recuperar lastrowid frente a RETURNING en PostgreSQL (Error 04), y el DDL académico completo (51 tablas) superaba las entidades operadas por la API (11 tablas), generando riesgo de incoherencia documental. |
| Alternativas consideradas | 1) Mantener SQLAlchemy ORM con dialectos personalizados; 2) Exigir PostgreSQL local mediante Docker para todo desarrollador; 3) Implementar adaptador SQL nativo dual (AdaptableConnection/AdaptableCursor) con matriz de correspondencia explícita. |
| Decisión adoptada | Se eliminó SQLAlchemy y se implementó database.py con soporte nativo para SQLite (PRAGMA foreign_keys=ON) y PostgreSQL (psycopg2), formalizando en MATRIZ_CORRESPONDENCIA_DATOS.md qué 11 tablas están en el MVP y cuáles 40 permanecen como modelo académico futuro. |
| Justificación de negocio | Permite arranque local en < 1 s, reduce consumo de memoria en instancias Free Tier y evita presentar ante la institución funcionalidades no implementadas como si estuvieran en producción. |
| Consecuencias y riesgos | La versión modular ya ejecuta migraciones hasta v005. Comprobar por separado restricciones, transacciones y permisos en SQLite y PostgreSQL. |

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
| Justificación de negocio | Estimar el límite de transporte en cada escenario antes de planificar un despacho. El costo de operar la arquitectura requiere un presupuesto de infraestructura y consumo. |
| Consecuencias y riesgos | El cálculo modular lee las rutas activas de arista_red desde v003. Una red de ejemplo permite enseñar el algoritmo. El despacho requiere capacidades vigentes y autorizadas. |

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
