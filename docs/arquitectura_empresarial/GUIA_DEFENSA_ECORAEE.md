# EcoRAEE Cloud · Guía de defensa de Arquitectura Empresarial

Si estás empezando, abre el [diccionario de siglas por semanas](GLOSARIO_DEFENSA_ECORAEE.md). Para leer las tablas, empieza por P (problema), OBJ (objetivo), B (brecha), INI (iniciativa) y KPI (indicador clave de desempeño).

Practica con [31 preguntas distribuidas por unidades y un simulacro de la semana 16](ESTUDIO_POR_UNIDADES.md).

**Tesis para abrir la exposición.** La institución necesita poder explicar qué ocurrió con cada aparato retirado, quién autorizó su destino y dónde está su evidencia. El diagnóstico encontró registros dispersos en papel y hojas de cálculo. La transformación empieza al asignar un QR en recepción y termina cuando la organización puede reconstruir la custodia y justificar el destino final. El éxito se mide sobre expedientes completos y decisiones operativas sustentadas.

**Cómo estudiar.** Sigue un problema hasta su indicador y enseña el control que lo protege. Distingue la propuesta académica, la verificación local y la observación del despliegue. Usa el [glosario](GLOSARIO_DEFENSA_ECORAEE.md) y el [registro de pruebas en AWS](../notebooklm/08_Pruebas_y_brechas.md).

## Del problema a una inversión justificable

Estas son las asociaciones del entregable AEI-02. Un problema describe un perjuicio observable. El objetivo expresa el resultado buscado. La brecha compara una capacidad actual con la requerida. La iniciativa consume recursos para cerrar esa diferencia. Usa los códigos de cada fila, aunque pertenezcan a series distintas.

| Problema / Hallazgo AS-IS | Objetivo (OBJ-) | Principio / Requisito (PA- / RA-) | Elementos TO-BE Asociados (Capacidad / Proceso / Info / App / Cloud) | Brecha | Iniciativa |
| --- | --- | --- | --- | --- | --- |
| P-01: Pérdida de trazabilidad del ciclo de vida (H-01, H-03) | OBJ-01 | PA-02, PA-07 / RA-01, RA-07 (RN-01, RN-08) | CAP-01, CAP-05, CAP-07, CAP-10 \| Proceso BPMN TO-BE (PRC-02, PRC-06) \| OI-03 (Dispositivo QR), OI-05 (Historial Estados), OI-10 (Destino Final) \| MOD-01, MOD-02, MOD-05, MOD-08 \| TEC-03 (EC2), TEC-04 (RDS) | B-01, B-02, B-04 | INI-01, INI-02, INI-04 |
| P-02: Redundancia e inconsistencia de datos (H-02, H-03) | OBJ-02 | PA-01, PA-05 / RA-02 (RN-02, RN-06) | CAP-01, CAP-02, CAP-03 \| Proceso BPMN TO-BE (PRC-02, PRC-03, PRC-04) \| OI-02 (Lote), OI-03 (Dispositivo), OI-04 (Evaluación), OI-06 (Inventario) \| MOD-02, MOD-03, MOD-04 \| TEC-04 (Amazon RDS en Subred Privada) | B-02, B-04 | INI-02, INI-04 |
| P-03: Control deficiente de inventario y capacidad (H-02) | OBJ-03 | PA-01, PA-05, PA-07 / RA-03 (RN-05, RN-06) | CAP-03, CAP-05, CAP-09 \| Proceso BPMN TO-BE (PRC-04, PRC-06) \| OI-06 (Inventario Atómico), OI-08 (Movimiento), OI-09 (Red Logística) \| MOD-04, MOD-05, MOD-07 (Flujo de Red) \| TEC-03 (EC2), TEC-04 (RDS) | B-02, B-05 | INI-02, INI-05 |
| P-04: Alta sobrecarga operativa manual (H-01, H-03) | OBJ-04 | PA-03, PA-05 / RA-04 (RN-01, RN-02) | CAP-01, CAP-02, CAP-08 \| Proceso BPMN TO-BE (PRC-02, PRC-03) \| OI-02 (Solicitud/Lote), OI-03 (Dispositivo QR), OI-04 (Evaluación) \| Portal Web SPA + MOD-02, MOD-03 \| TEC-01 (S3 Web), TEC-03 (EC2) | B-01, B-04 | INI-01, INI-04 |
| P-05: Dificultad para ubicar evidencias y auditar (H-04) | OBJ-05 | PA-04, PA-06, PA-07 / RA-05, RA-07 (RN-03, RN-07) | CAP-04, CAP-07, CAP-10 \| Proceso BPMN TO-BE (PRC-05, PRC-06) \| OI-01 (Actor/Rol), OI-07 (Evidencia Digital) \| MOD-01 (RBAC), MOD-06 (Servicio Evidencias) \| TEC-05 (S3 Privado), TEC-06 (IAM), TEC-07 (CloudWatch) | B-03, B-06 | INI-03, INI-06 |
| P-06: Imposibilidad de generar KPIs en tiempo real (H-03) | OBJ-06 | PA-01, PA-05 / RA-06 (RN-04, RN-08) | CAP-06, CAP-09 \| Proceso BPMN TO-BE (PRC-01, PRC-07) \| OI-05 (Historial), OI-09 (Resultado Flujo), OI-10 (Destino Final y KPIs) \| MOD-07 (Motor Flujo), MOD-08 (Trazabilidad y KPIs) \| TEC-03 (EC2), TEC-04 (RDS), TEC-07 (CloudWatch) | B-03, B-04, B-05 | INI-03, INI-04, INI-05 |

**Ejemplo de examen.** Si recepción captura una foto pero el operario no puede recuperar el expediente por QR, se completó una actividad sin alcanzar el objetivo de trazabilidad. Comprueba la asociación equipo–evidencia, recupera el archivo con un usuario autorizado y sigue el historial hasta el certificado. La prueba local documentada cubrió alta, fotografía y persistencia. El cierre institucional requiere además evidencia de entrega al receptor.

## Seis vistas para seguir un mismo equipo

| Vista de AEI-02 | Qué debe explicar el equipo | Pregunta de comprobación |
|---|---|---|
| D1 Capacidades | Recepción, custodia, evaluación y disposición describen lo que la institución debe saber hacer. | ¿Qué capacidad se pierde si falla el registro en origen? |
| D2 Proceso | Los carriles asignan responsabilidad. La decisión tras el diagnóstico dirige el equipo hacia reutilización, reparación o tratamiento final. | ¿Quién puede autorizar donar y con qué diagnóstico? |
| D3 Información | El QR identifica el equipo. La clave interna enlaza sus registros y la clave de objeto identifica cada foto. | ¿Cómo se reconstruye la relación entre foto, equipo y operador? |
| D4 Aplicaciones | Los módulos lógicos sirven capacidades. Varias funciones de registro y trazabilidad comparten el servicio devices. | ¿Qué módulo consume qué información? |
| D5 Tecnología | El diseño histórico usa EC2. La versión modular declara ECS, RDS, S3, CloudFront, ALB y Lambda. | ¿Dónde se ejecuta hoy cada artefacto y con qué prueba? |
| D6 Integración | Conecta actor → proceso → capacidad → dato → módulo → tecnología. | ¿Qué resultado concreto recibe el auditor al final? |

[Fuentes de las seis vistas](diagramas_fuentes_y_renders/) · [Catálogos y matriz de fase D](Assignment_Phase_D_TOGAF.md).

## Decisiones que debes poder defender

Los marcos dan criterios para razonar. La selección de FastAPI, PostgreSQL o un proveedor concreto corresponde al equipo. Distingue la orientación de la norma de la prueba de implementación.

| Decisión y referencia | Por qué se tomó y qué cuesta | Evidencia y límite |
|---|---|---|
| Modelar negocio, datos, aplicaciones y tecnología con TOGAF ADM | Permite relacionar cada gasto tecnológico con una capacidad y un interesado. Mantener vistas consistentes requiere revisar los diagramas tras cada cambio. | D1–D6 y matriz de trazabilidad. La vista tecnológica académica requiere actualización para ECS. |
| Representar los traspasos con BPMN y decisiones XOR | Hace visibles la responsabilidad y las salidas mutuamente excluyentes. Una compuerta dibujada necesita una regla verificable en la API. | D2 y RN-04. Intentar registrar un destino incompatible forma parte del criterio de aceptación. |
| ADR-001 · SQL parametrizado, esquema relacional y PostgreSQL | Las transacciones y claves foráneas protegen relaciones entre dispositivo, historial y evidencia. El adaptador exige probar dos dialectos. | En PostgreSQL, v002 aporta diez referencias y v004 otras ocho. Para demostrar tercera forma normal hay que estudiar claves candidatas y dependencias funcionales por relación. |
| ADR-002 · Foto en S3 privado, metadatos en la BD y enlace temporal | Facilita recuperar archivos sin enviar binarios en cada consulta de inventario. S3 y PostgreSQL tienen confirmaciones independientes. | Se probó persistencia local. Comprobar en AWS acceso privado, vencimiento y reconciliación si falla una escritura. SHA-256 comprueba integridad al comparar con un resumen confiable. |
| ADR-003 · Edmonds–Karp para la red logística | Las capacidades de las aristas limitan el flujo desde el origen hasta el destino. Un corte mínimo muestra dónde ampliar capacidad. La calidad del resultado depende de los datos de entrada. | Comparar escenario base y contingencia y comprobar en arista_red si los datos son de ejemplo o de operación. El algoritmo optimiza flujo, no distancia ni costo. |
| ADR-004 · EC2 y PM2 en Parte II; ECS Fargate para la versión modular | PM2 supervisaba un proceso. ECS permite liberar imágenes por servicio y comprobar destinos por ruta. Aumentan costos e interacciones de red. | Compose verifica las cuatro APIs en local. CloudFormation declara cuatro grupos del ALB. Falta evidenciar su estado en la cuenta. |
| ADR-005 · SPA estática servida por S3 y CloudFront | Reduce dependencias de compilación y distribuye recursos estáticos. La caché y los datos de demostración pueden mostrar datos antiguos. | Verificar la versión publicada y contrastar el registro con la API y RDS. El servidor debe autorizar cada operación aunque la interfaz oculte un botón. |
| SQS y Lambda para trabajo posterior al registro | Permiten procesar auditoría fuera de la petición interactiva. Introducen demora, reintentos y posibles duplicados. | Verificar que un evento llega a destino y revisar la cola de mensajes fallidos. La invocación del validador por S3 requiere comprobar la notificación real. |
| Migración única previa a ECS con bloqueo en PostgreSQL | Evita carreras de los cuatro servicios. Ante referencias huérfanas se detiene la liberación para corregir los datos de origen. | La prueba concurrente y la conservación de la fila huérfana están documentadas en la bitácora. |
| RBAC en la aplicación e IAM por recurso en AWS | Autorizar una baja y publicar un archivo web son responsabilidades distintas. Limitar permisos reduce el impacto de un error y exige administrar más roles. | Revisar permisos efectivos por identidad. El rol de diagnóstico del backend tiene alcance inferior al requerido para desplegar. |

[Colección ADR](../adr/) · [Implementación vigente](../../produccion/) · [Guía operativa por integrante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md).

### Riesgo de confundir identificación con custodia

Un QR permite recuperar el expediente incluso si se pega una copia en otro aparato. El operador compara modelo, foto y serie antes de registrar un traslado. El auditor revisa responsable, fecha y secuencia. Si no coinciden, el equipo debe investigar la discrepancia antes de continuar. Como indicador de control, divide las etiquetas que recuperaron el equipo físico correcto entre el total de etiquetas revisadas y registra los casos fallidos. La prueba de laboratorio valida la lectura y deja abierta la medición en campo.

## Registro y tratamiento de riesgos

Un riesgo enlaza causa, evento incierto y consecuencia sobre un objetivo. Una brecha ya observada puede ser su causa. La tabla reproduce las valoraciones cualitativas del equipo en AEI-03.

| ID / dominio | Riesgo | Probabilidad | Impacto | Mitigación y responsable |
| --- | --- | --- | --- | --- |
| R-01 / Información | Desalineación entre las 51 tablas del modelo académico SQL Server y las 16 tablas de la versión modular v005, incluidas dos técnicas, que genere fallos al ampliar funcionalidades. | Alta | Alto | Mantener MATRIZ_CORRESPONDENCIA_DATOS.md, adoptar migraciones versionadas antes de nuevas entidades y exigir revisión del Responsable de Datos en el ARB. |
| R-02 / Tecnología y Seguridad | Configurar un origen HTTP de laboratorio o exponer credenciales en tareas. | Media | Alto | Verificar HTTPS al origen, cabecera de CloudFront, acceso IAM a RDS y denegación de consultas sin firma (Cloud). |
| R-03 / Negocio y Aplicaciones | Recepción sin confirmar tras despachar un equipo. El manifiesto persiste desde v004. | Alta inicial | Medio | Conciliar movimientos abiertos con logística y medir retrasos antes de valorar el riesgo residual. |
| R-04 / Aplicaciones y Calidad | Actualizar tareas ECS sin validar contratos ni migraciones. | Media | Medio | Exigir integración continua, ensayo PostgreSQL y prueba del portal con la misma versión (Calidad). |
| R-05 / Disponibilidad | Caída de una tarea única o de la base durante acopio. | Media | Alto | Medir recuperación de ECS, verificar respaldos y ensayar restauración de RDS (Cloud). |
| R-06 / Negocio y Ética | Error operativo de clasificación o resistencia al cambio que derive en donación indebida de chatarra (violación RN-04). | Baja | Alto | Mantener validación obligatoria RN-04 en devices-service/app/main.py, foto obligatoria al ingreso, guías visuales UIDE y capacitación práctica por rol (Representante Negocio). |

**Cómo decidir bajo ISO 31000.** Define alcance y criterios antes de evaluar. Estima probabilidad por exposición, incidentes o pruebas y puntúa el impacto por pérdida de custodia, disponibilidad, privacidad o costo. El propietario propone tratamiento, fecha y evidencia. El ARB revisa la exposición residual tras probar el control y registra quién acepta el riesgo pendiente. Las valoraciones académicas necesitan revisión con datos de operación.

| Escenario adicional de la versión modular | Evaluación inicial propuesta y motivo | Tratamiento, dueño y evidencia de cierre |
|---|---|---|
| Un expediente cerrado tiene un informe de auditoría incompleto | Impacto alto en la rendición de cuentas. Los cuatro informes consultados mostraron esa discrepancia. Falta medir su frecuencia en operación. | Matias coteja el acta, Ihair rastrea el evento y Daniel repite la consulta. El responsable del proceso acepta el cierre cuando coinciden las tres evidencias. |
| El origen del balanceador acepta tráfico sin cifrar en un entorno de pruebas | Impacto alto sobre confidencialidad del tráfico de identidad. Probabilidad pendiente de medir según exposición del origen. | Ihair configura TLS en el origen y revisa acceso directo. Cierre con prueba del certificado, listener y reglas efectivas. |
| Confundir rutas de ensayo con capacidades reales | Impacto alto si se programan traslados con datos de ejemplo. | Matias verifica origen_datos, es_ejemplo y las capacidades aprobadas. Ante un fallo la interfaz muestra N/D. |
| El objeto de evidencia y su registro se guardan parcialmente | Impacto alto sobre la auditoría. Puede ocurrir si un sistema confirma y el otro falla. | Ihair y Matias reconcilian objetos y filas y prueban un reintento. Medir registros sin archivo y archivos sin asociación. |
| Sobrecosto por mantener ALB, tareas y RDS activos tras la demo | Impacto depende del presupuesto autorizado y del tiempo activo. | Ihair registra presupuesto y duración, revisa gasto y acuerda cierre con respaldo antes de retirar recursos. |
| Un operador reanuda el uso de Excel en paralelo | Impacto alto sobre dato único y adopción. Depende de capacitación y disponibilidad del nuevo flujo. | Daniel acompaña un piloto de recepción. El dueño del proceso compara expedientes y autoriza el corte cuando cuadran. |

Revisar ante cada liberación, cambio de proceso o incidente. Si una mitigación falla, registrar riesgo abierto, responsable y siguiente revisión. Un respaldo aporta evidencia de recuperación cuando se demuestra una restauración.

## Indicadores, prioridades y gobierno

| ID / objetivo | Indicador | Cálculo / fuente | Línea base | Meta y/o resultado |
| --- | --- | --- | --- | --- |
| KPI-01 / OBJ-01 | Porcentaje de trazabilidad completa hasta cierre certificado | (Equipos en TRAZABILIDAD_CERRADA con acta y evidencia / Total ingresados) × 100 desde historial_estado y destino_final. | Supuesta (AS-IS): 0% de cierre verificable fuera del campus (trazabilidad truncada en Excel/papel). | Meta futura: ≥ 95% en operación UIDA. Avance MVP: Flujo secuencial y cierre implementados en API; sin medición sobre lotes reales de campo. |
| KPI-02 / OBJ-02 | Duplicidad de QR almacenados | (Filas con QR repetido que exceden la primera aparición / total de filas con QR) × 100. Medir por separado los intentos rechazados sobre el total de intentos. | El diagnóstico histórico menciona inconsistencias de digitación. Falta una línea base comparable de duplicados. | Meta propuesta de 0 % de duplicidad en la base. Verificar restricción de unicidad, rechazo HTTP 409 y conteo real. |
| KPI-03 / OBJ-04 | Tiempo promedio de ciclo de registro e ingreso en origen | Tiempo transcurrido desde recepción física hasta emisión de QR y carga de foto inicial en SPA/API. | Supuesta (AS-IS): 18–25 min/equipo (formulario físico, transcripción Excel y fotos por WhatsApp). | Meta futura: ≤ 3 min/equipo. Avance MVP: Formulario SPA unificado + carga directa implementados; medición en campo pendiente para Fase 3. |
| KPI-04 / OBJ-05 | Cobertura de evidencias | Equipos con una evidencia recuperable y verificada / total del periodo × 100. Para medir dos hitos exigir evidencia válida de ambos en el numerador. | Supuesto académico inferior al 20 % de evidencia indexada. | Meta propuesta de 100 % en ingreso y cierre. La marca de foto en 12 de 32 equipos de la consulta inicial solo acredita metadatos. |
| KPI-05 / OBJ-03, OBJ-06 | Tiempo de elaboración de reportes | Medir el ciclo completo de preparación de un informe comparable. Registrar aparte la latencia de /api/v1/network/optimize-flow y /api/v1/devices/stats/dashboard. | Supuesto académico de 2 a 4 días al mes para consolidación manual. | El tablero calcula tasas con los registros activos. La meta técnica de menos de 5 segundos exige cronometrar. El flujo de 3100 o 2000 kg/semana mide capacidad de ejemplo. |

Para cada KPI indica población, período, fuente y responsable. Si se divide por expedientes cerrados y el período tiene cero cierres, informa «sin casos». Si solo hay datos semilla, presenta un cálculo ilustrativo. Verifica en RDS y con el dueño de negocio cualquier cifra que pretendas presentar como resultado institucional.

**Cómo interpretar la hoja de ruta de AEI-03.** Los plazos y responsables siguientes son una propuesta de adopción institucional. El diseño histórico de EC2 con PM2 y Nginx evolucionó a cuatro servicios en ECS Fargate. La demostración en AWS y la adopción de seis meses tienen alcances diferentes.

| Fase / periodo | Iniciativas INI- | Responsable | Dependencias | Resultado esperado |
| --- | --- | --- | --- | --- |
| 1. Preparación (Meses 1–2 / Sem. 1–6) | INI-06, INI-01 | Arquitecto Cloud/Backend (Ihair Llamuca) y Representante del Negocio UIDA (Daniel Pazmiño) | Aprobación de cuenta AWS Free Tier, constitución del ARB simplificado y cierre de MATRIZ_CORRESPONDENCIA_DATOS.md. | VPC/RDS/S3/IAM provisionados vía CloudFormation, Nginx HTTPS con dominio activo (puerto 8000 cerrado), manual BPMN aprobado y catálogo RBAC institucional. |
| 2. Implementación (Meses 2–4 / Sem. 7–14) | INI-02, INI-04, INI-03 | Responsable de Datos (Matías Herrera), Arquitecto Backend (Ihair Llamuca) y Líder Frontend UX (Daniel Pazmiño) | Fase 1 completada (entorno cloud seguro y reglas BPMN validadas); contrato OpenAPI y migraciones SQL versionadas aprobadas. | Esquema canónico consolidado con integridad referencial, endpoints persistentes de movimientos/bodega 1:1, dashboard con KPIs reales de BD, S3 unificado y suite pytest + ruff en verde en CI. |
| 3. Consolidación (Meses 5–6 / Sem. 15–24) | INI-05 + Estabilización y corte operativo | Comité ARB, Seguridad/Calidad y Coordinación Logística UIDA | Fase 2 operando sobre datos reales en producción y pruebas integradas end-to-end aprobadas. | Edmonds-Karp leyendo dinámicamente arista_red desde RDS, alarmas CloudWatch activas, retiro definitivo de hojas Excel/WhatsApp y gobierno continuo de cambios bajo el ARB. |

La hoja de ruta de seis meses es una propuesta institucional. En el comité simplificado, el solicitante presenta una RFC con el objetivo, la brecha y los dominios afectados. El ARB evalúa alternativas, impacto y riesgos. Registra en un ADR la decisión o excepción, dueño y plazo. El equipo implementa por PR, reúne evidencia y vuelve a medir el indicador. Un ejemplo es la transición EC2 → ECS: exige actualizar D5, permisos, costos, pruebas del ALB y manual operativo. [Hoja de ruta y gobierno](AEI-03_Semana16_EcoRAEE/).

## Biomímesis y economía circular

La economía circular busca conservar el valor de productos y materiales. La biomímesis aporta un método para diseñar cómo hacerlo. En un bosque, los descomponedores transforman hojas caídas y liberan nutrientes que otras plantas aprovechan. Podemos adaptar ese principio conectando la salida de un proceso con la necesidad de otro. [Biomimicry Institute](https://biomimicry.org/inspiration/what-is-biomimicry/)

En EcoRAEE propondría que el técnico valide cada pieza recuperada, que bodega registre su procedencia y que el taller confirme su instalación en un equipo compatible. El expediente vincularía los códigos de ambos equipos. Así se podría auditar qué pieza se aprovechó, quién la validó y dónde terminó. Es una propuesta de evolución para la semana 15.

## Preguntas para ensayar ante el profesor

| Pregunta | Respuesta que puedes defender |
|---|---|
| ¿Por qué es arquitectura empresarial? | La decisión de etiquetar en recepción cambia responsabilidades, información y controles de custodia. La plataforma materializa ese cambio. Demuestro la cadena en D6. |
| ¿Qué partes de ADM aplicaron? | Visión y objetivos en A, capacidades y proceso en B, datos y aplicaciones en C, tecnología en D, iniciativas y secuencia en E/F, revisión de implementación en G y gestión del cambio en H. Explico qué entregable respalda cada fase. |
| ¿Cómo comprueban la segregación de funciones? | Identifico quién registra, evalúa y autoriza destino. Pruebo la operación con un rol permitido y otro restringido y conservo respuesta y registro de auditoría. |
| ¿Por qué separar servicios si comparten base? | Separamos despliegue y responsabilidades de API. El esquema compartido mantiene acoplamiento al cambiar tablas y requiere migraciones compatibles y coordinación entre servicios. |
| ¿Un 200 en el balanceador demuestra disponibilidad? | Consulto los cuatro prefijos y verifico identidad de servicio, conectividad con BD y salud de cada grupo. La respuesta fija por defecto puede dar 200 sin llegar a un servicio. |
| ¿Cómo se prueba integridad y normalización? | Para integridad intento insertar una referencia inválida. Para normalización explico de qué clave depende cada atributo y si hay dependencia transitiva. Son pruebas diferentes. |
| ¿Cómo se demuestra que un KPI mejoró? | Comparo la misma definición y ventana en la línea base y el piloto. Declaro los casos excluidos y la fuente. Un objetivo de mejora necesita medición posterior. |
| ¿Qué pasa si se cae RDS? | Las operaciones transaccionales dependen de RDS. Se debe medir el tiempo de recuperación y la pérdida tolerable con restauraciones de prueba. No hay cifra de SLA demostrada en esta guía. |
| ¿Cuál es el límite ético de la reutilización? | La decisión combina aptitud técnica, destino autorizado y protección de información del equipo retirado. Registro el diagnóstico y la evidencia de saneamiento antes de una entrega. |
| ¿Qué mostrarías en tres minutos? | Elijo un QR, muestro recepción y foto, consulto historial, explico quién puede cambiar el estado y cierro con la brecha y el KPI que ese expediente permite medir. |
| ¿Cómo defienden el estado del proyecto? | Pasaron 27 pruebas de pytest y, por separado, la lectura local de etiquetas. En AWS se comprobaron cuatro servicios, una foto y el cálculo de red. En cuatro cierres con acta el informe seguía en seguimiento. Falta repetir la consulta privada y contrastar eventos antes de declarar la conciliación. |

## Referencias y alcance

El estándar TOGAF orienta dominios, vistas, brechas y gobierno. BPMN aporta semántica para eventos, actividades, participantes y decisiones. ISO 31000 orienta evaluación y tratamiento de riesgos. ISO/IEC 25010 proporciona vocabulario para discutir calidad del producto, por ejemplo seguridad, fiabilidad y mantenibilidad. El uso de estos marcos expresa alineación de diseño. Una declaración de conformidad requeriría evaluación específica. [TOGAF](https://www.opengroup.org/togaf) · [OMG BPMN 2.0.2](https://www.omg.org/spec/BPMN/2.0.2) · [ISO 31000](https://www.iso.org/standard/65694.html) · [ISO/IEC 25010](https://www.iso.org/standard/78176.html).

[Diagnóstico AS-IS](Fase%201%20-%20Diagnostico%20y%20Arquitectura%20Empresarial%20AS-IS.pdf) · [Diseño TO-BE AEI-02](Grupo_Pazmino_Herrera_Llamuca_AEI02_EcoRAEE_TO-BE.docx) · [Gobierno, riesgos y KPI AEI-03](AEI-03_Semana16_EcoRAEE/Grupo_8_Pazmino_Herrera_Llamuca_AEI03_Semana16_EcoRAEE.docx).
