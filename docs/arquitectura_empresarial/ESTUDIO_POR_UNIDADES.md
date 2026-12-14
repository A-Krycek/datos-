# Defensa oral de EcoRAEE por unidades

Antes de ensayar, consulta [cómo leer los códigos de los entregables](GLOSARIO_DEFENSA_ECORAEE.md). Repasa las siglas de cada bloque y después intenta explicar el ejemplo en voz alta sin usar iniciales.

El temario aporta títulos y actividades. Las preguntas son simulaciones para practicar. Las referencias a D1–D6 corresponden a AEI-02. Los riesgos, metas y plazos proceden de AEI-03. Los ejemplos numéricos de práctica son hipotéticos.

**Ensayo de 20 minutos.** Dedica cuatro minutos a cada unidad. Lee solo las preguntas en negrita, responde en voz alta y contrasta tu respuesta con el texto. Reserva los últimos cuatro minutos para el caso final. Por cada respuesta intenta nombrar una decisión, a quién beneficia, dónde se comprueba y qué sigue pendiente.

## Unidad 1 · Semanas 1 a 5 · Fundamentos y marcos

Repasa [los marcos y sus nombres completos](GLOSARIO_DEFENSA_ECORAEE.md#semanas-1-a-5--fundamentos-y-marcos). Recuerda que ADM es el método de desarrollo de arquitectura dentro del marco TOGAF.

**1. Si mañana cambiamos de proveedor cloud, ¿qué parte de la arquitectura empresarial permanece?** La organización sigue necesitando identificar el equipo, asignar custodia, decidir su destino y justificar el cierre. Cambiarían la infraestructura, los permisos técnicos y las integraciones. Empezaría por el proceso y sus reglas para decidir qué debe preservar la migración. [D6, vista integrada](diagramas_fuentes_y_renders/D6_Vista_Integrada_TO-BE.png)

**2. ¿Cómo justificarías la inversión ante dirección?** Hoy una foto dispersa obliga a buscarla manualmente (P-05). OBJ-05 exige poder auditar. Vincular OI-07 al equipo y controlar su acceso aborda B-03 y B-06 mediante INI-03 e INI-06. Mediría cobertura con KPI-04 y tiempo de recuperación de expedientes. Para calcular el beneficio mensual multiplicaría búsquedas por minutos ahorrados y coste por minuto, descontando operación, soporte y capacitación. Falta medir esos valores en campo.

**3. ¿Qué puede salir mal aunque la aplicación funcione?** Si recepción sigue usando Excel en paralelo, aparecen dos versiones del inventario. El responsable de bodega debe conciliar diferencias, acordar la fuente oficial y medir qué proporción de entregas se captura en origen. La nube facilita el acceso compartido. La adopción depende de ese acuerdo operativo.

**4. ¿Cuáles son los seis artefactos de arquitectura empresarial?** Uso la clasificación CSVLOD de Kotusev como interpretación de la lectura anunciada. Clasifico por la decisión que apoya cada artefacto. Un diagrama puede contribuir a varias categorías. [Lectura de Kotusev](https://kotusev.com/Enterprise%20Architecture%20Artifacts%20-%20Facts%20and%20Decisions.pdf)

| Tipo | Pregunta que resuelve | Ejemplo de EcoRAEE para explicar |
|---|---|---|
| Considerations · criterios | ¿Qué nos orienta? | PA-01 orienta la elección de una fuente oficial de datos. |
| Standards · estándares | ¿Qué convención compartimos? | Proponer una convención común de QR, errores y versiones de API. |
| Visions · visiones | ¿Qué capacidades queremos? | Dirección prioriza trazabilidad y capacidad logística en D1. |
| Landscapes · panoramas | ¿Qué existe y cómo se conecta? | El inventario AS-IS ubica hojas, fotos y actas dispersas. |
| Outlines · esquemas de solución | ¿Qué iniciativa merece financiación? | Para INI-03 resumir alcance, responsables, dependencia de datos y beneficio. |
| Designs · diseños | ¿Cómo se construye? | Los ingenieros consultan las rutas del balanceador y definiciones de tareas en CloudFormation. |

**5. ¿En qué fase de TOGAF estamos si ya programamos?** Depende de la decisión que estamos tomando. En la fase preliminar acordamos principios y quién decide. A formula la visión, B trabaja el proceso, C los datos y aplicaciones, D la tecnología. E agrupa soluciones y F ordena la migración. G compara implementación y diseño. H evalúa cambios como sustituir EC2 por Fargate. Gestionar requisitos atraviesa el ciclo. Si cambia RN-04, vuelvo al proceso, al contrato de evaluación y a las pruebas. Es una aplicación académica del ADM. [TOGAF](https://www.opengroup.org/togaf)

**6. ¿Qué descubre Zachman que podría pasar inadvertido en un diagrama AWS?** Cruzaría seis preguntas con perspectivas. Para el responsable de bodega, qué es el equipo, cómo se transfiere, dónde está, quién responde, cuándo cambia la custodia y por qué se exige el acta. Para el diseñador, la misma fila de preguntas conduce a entidades, operaciones, nodos, roles, eventos y restricciones. Si sé dónde está RDS pero desconozco quién acepta la entrega, falta una decisión de negocio. Zachman organiza descripciones y ADM orienta el trabajo para producirlas.

**7. Si el centro incorporara una báscula conectada, ¿cómo aplicarías los tres marcos industriales?** Es un escenario de ampliación. El expediente actual gestiona equipos retirados. La automatización física exigiría evidencia adicional.

| Marco | Aplicación al mismo pesaje | Repregunta |
|---|---|---|
| ISA-95 | Nivel 0, proceso físico. 1, sensor. 2, supervisión y control. 3, operación del centro que acepta el peso. 4, planificación institucional que usa los totales. | ¿Dónde está EcoRAEE? Sus funciones se pueden relacionar por analogía con operaciones y planificación. Un servidor puede alojar funciones de varios niveles. |
| RAMI 4.0 | Ubico el activo en tres ejes. Jerarquía desde equipo hasta empresa, ciclo de vida desde tipo de báscula hasta unidad concreta, y capas de activo, integración, comunicación, información, función y negocio. | ¿Qué cambia al reemplazar la báscula? Cambia la instancia y su calibración. Se puede mantener el contrato de peso, unidad, fecha y calidad. |
| IEC 61499 | En una automatización distribuida se podrían modelar bloques funcionales con entradas y salidas de eventos y datos para recibir una lectura y validarla. | ¿Una Lambda prueba conformidad? Recibir eventos solo muestra una semejanza. Habría que demostrar el modelo de bloques y su ejecución en dispositivos. |

Referencias para profundizar en [ISA-95](https://www.isa.org/standards/isa-95-series-of-standards), [RAMI 4.0](https://www.plattform-i40.de/IP/Redaktion/DE/Downloads/Publikation/hm-2018-manufactoring.pdf?__blob=publicationFile&v=1) e [IEC 61499-1](https://webstore.iec.ch/en/publication/5506).

## Unidad 2 · Semanas 6 a 8 · Negocio e información

Repasa [procesos y datos](GLOSARIO_DEFENSA_ECORAEE.md#semanas-6-a-8--negocio-e-información). Al leer IA en esta unidad piensa en arquitectura de información.

**8. ¿Cómo diferencias capacidad, proceso y aplicación?** CAP-09 expresa la capacidad de analizar la red. En el proceso, logística revisa la capacidad antes de despachar. MOD-07 aporta el cálculo. Si el cálculo se externaliza, logística conserva la responsabilidad de decidir. [D1, capacidades](diagramas_fuentes_y_renders/D1_Mapa_Capacidades_TO-BE.png) · [D2, proceso](diagramas_fuentes_y_renders/D2_Proceso_Principal_TO-BE.png)

**9. Dibuja el proceso en BPMN y defiende las compuertas.** Inicio con un RAEE disponible. Recepción verifica procedencia, asigna QR y toma foto. El técnico diagnostica. G1 decide la clasificación, G2 permite reprogramar ante falta de capacidad y G3 controla el destino ético. Una XOR elige una ruta según condiciones excluyentes. Usaría una paralela para trabajos independientes que deban completarse ambos. El acta es un objeto de datos. El evento final representa el cierre verificado. [BPMN 2.0.2](https://www.omg.org/spec/BPMN/2.0.2)

**10. ¿Qué corregirías si el donante fuera externo?** D2 lo representa en un carril de UIDA. Si actúa como participante autónomo, dibujaría otro pool con mensajes de solicitud y confirmación. Dentro del proceso institucional mantendría flujos de secuencia entre actividades de distintos carriles. Aclararía quién recibe el acta y qué sucede si vence el plazo sin confirmación.

**11. ¿Qué diferencia hay entre dato, información y decisión?** Una lectura de 20 kg es un dato. Asociada a una ruta con 15 kg disponibles para esa semana revela un exceso de 5 kg. Logística decide reprogramar o repartir cuando se permita. Conservaría origen, unidad, momento y responsable. Una medición industrial además necesita calidad y estado de calibración.

**12. ¿Por qué D3 tiene diez objetos y la base puede tener otra cantidad de tablas?** El modelo conceptual define significado y relaciones. El lógico concreta cardinalidades y claves. El físico decide tipos, índices y tablas auxiliares. OI-03 identifica el dispositivo y OI-07 sus evidencias. Un equipo puede acumular varias fotos. Para defender 3FN comprobaría las dependencias funcionales. Si la identidad del centro determina su nombre, repetirlo en cada dispositivo introduce una dependencia transitiva y riesgo de actualizaciones inconsistentes. Una FK por sí sola solo controla referencias. [D3, información](diagramas_fuentes_y_renders/D3_Arquitectura_Informacion_TO-BE.png)

**13. ¿Qué demostraría que una foto es fiable?** Comprobaría su vínculo al QR, autor, fecha, etapa y permisos. Compararía el hash del archivo recuperado con un registro de confianza. Un archivo equivocado también puede conservar su hash. Por eso el operador debe validar que corresponda al equipo. Si falla la carga tras registrar el dispositivo, propondría marcar la evidencia pendiente y permitir reintento sin duplicar el equipo.

## Unidad 3 · Semanas 9 a 11 · Aplicaciones y tecnología

Repasa [aplicaciones y servicios de nube](GLOSARIO_DEFENSA_ECORAEE.md#semanas-9-a-11--aplicaciones-y-tecnología). Sigue una petición desde el balanceador (ALB) hasta la base relacional (RDS).

**14. ¿Por qué ocho módulos de negocio y cuatro microservicios?** D4 expresa responsabilidades lógicas. En el código, autenticación controla identidad, dispositivos agrupa registro, evaluación y expediente, evidencias gestiona archivos y red calcula capacidad. Agrupar operaciones relacionadas facilita compartir reglas. Para detectar huecos revisaría cada módulo hasta encontrar su operación persistente, especialmente bodega y transferencias. [D4, aplicaciones](diagramas_fuentes_y_renders/D4_Arquitectura_Aplicaciones_TO-BE.png) · [APIs](../../produccion/microservices/)

**15. ¿Era necesario abandonar el monolito?** Para un piloto pequeño, un proceso simplifica pruebas y transacciones. La separación permite publicar una corrección de evidencias o ampliar la capacidad de cálculo por separado. El coste incluye llamadas remotas, manejo de fallos y coordinación por esquema compartido. Mediría frecuencia de cambios y carga por servicio antes de dividir más. Una modificación incompatible del esquema obliga a coordinar versiones.

**16. ¿Cómo distingues la ausencia de fotos de una caída?** En full-dossier el servicio de dispositivos consulta evidencias y red mediante HTTP. Ante un fallo de transporte entrega el estado unreachable. Una lista vacía puede acompañar ese fallo. Antes de decidir que falta una foto reviso service_status. Propondría mostrar «pendiente de verificación» y exigir una consulta válida antes del cierre. [Código del expediente](../../produccion/microservices/devices-service/app/main.py#L419)

**17. ¿Por qué combinar llamadas y eventos?** La consulta de un expediente requiere una respuesta inmediata. La auditoría puede procesarse después por SQS y Lambda. Si el consumidor recibe el mismo evento dos veces, propondría deduplicar por identificador estable. Si la escritura en RDS termina y el envío falla, una bandeja de salida transaccional permitiría reintentar. Para verificarla simularía ese fallo y buscaría un único registro final. [Plantilla serverless](../../produccion/serverless/template.yaml)

**18. ¿Cómo explicas la fase D y el cambio del diseño?** D5 conserva la propuesta académica de EC2. La plantilla posterior define distribución del frontend desde S3 por CloudFront, balanceador con rutas hacia tareas ECS Fargate, PostgreSQL en RDS y archivos en S3. Una máquina virtual dispone de un sistema invitado. Un contenedor empaqueta el proceso y sus dependencias. Con Fargate el proveedor gestiona los servidores y el equipo conserva responsabilidad por imágenes, permisos, red y dimensionamiento. Para afirmar qué está desplegado mostraría el stack activo y las revisiones en ejecución. [D5](diagramas_fuentes_y_renders/D5_Arquitectura_Tecnologica_TO-BE.png) · [Fase D](Assignment_Phase_D_TOGAF.md) · [Infraestructura](../../produccion/infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml)

**19. ¿Cómo lo representarías con ArchiMate?** Asignaría el rol de operador al proceso de recepción. Ese proceso utiliza el servicio de registro que realiza una función del componente Dispositivos. La función escribe el objeto de datos del equipo. En tecnología mostraría el entorno de ejecución y el servicio de persistencia. Para mostrar el orden preciso y las excepciones volvería a D2. Es una propuesta de modelado para explicar las relaciones entre capas.

**20. ¿Cómo cambia la seguridad entre TI y tecnología operacional?** En el portal protegería identidad, expedientes y disponibilidad. En un centro automatizado también evaluaría consecuencias físicas, continuidad y latencia antes de actualizar un controlador. Para R-02 comprobaría cifrado en cada tramo. La plantilla exige HTTPS desde CloudFront al ALB en staging y prod. Dev admite HTTP al origen. Verificar también el tramo interno entre ALB y tareas antes de afirmar cifrado extremo a extremo.

**21. ¿Qué brecha priorizas y por qué?** B-01 define responsabilidades y B-06 prepara el acceso seguro. B-02 establece datos comunes que necesitan B-03 y B-04. B-05 puede generar una cifra precisa con capacidades desactualizadas. Antes de usarla para despachar exigiría validar la vigencia de cada ruta. Si hay saturación urgente, adelantaría la captura y validación de capacidad. [Seis brechas e iniciativas](GLOSARIO_DEFENSA_ECORAEE.md)

## Unidad 4 · Semanas 12 a 15 · Gobierno, cambio y futuro

Repasa [gobierno y recuperación](GLOSARIO_DEFENSA_ECORAEE.md#semanas-12-a-16--gobierno-riesgos-y-futuro). Para explicar un cambio identifica la solicitud (RFC), el comité (ARB) y el registro de decisión (ADR).

**22. ¿Quién puede cambiar RN-04?** Un técnico que quiere donar un equipo clasificado como no recuperable debe solicitar revisión de diagnóstico. Una modificación de la regla exige una RFC con impacto y decisión del comité de arquitectura según AEI-03. Negocio responde por el criterio, datos por la historia, desarrollo por la validación y calidad por la prueba. Documentaría la decisión en un ADR y verificaría que la API rechace la combinación prohibida. [Gobierno propuesto](AEI-03_Semana16_EcoRAEE/D2_Gobierno_ARB_Cambios_EcoRAEE.png) · [Validación](../../produccion/microservices/devices-service/app/main.py#L177)

**23. ¿Qué harías si el personal rechaza el sistema?** Entrevistaría al operador en recepción, observaría una jornada y registraría dónde repite trabajo. Pilotaría el flujo con un centro y formación por rol. Compararía tiempo por equipo y errores antes y después. Si baja el tiempo pero aumentan expedientes incompletos, ajustaría el formulario antes de ampliar. Así aplico planificar, hacer, verificar y actuar.

**24. Defiende un riesgo sin inventar probabilidades.** R-03 partió del riesgo de perder el manifiesto al cerrar el navegador. v004 guarda salida y recepción por separado y reserva capacidad. El riesgo residual es una entrega sin confirmar. Logística debe medir cuántos despachos superan el plazo acordado, identificar al responsable y revisar esos casos con el comité antes de recalificar el riesgo.

**25. ¿Qué riesgo cambió con la arquitectura?** R-05 consideraba una instancia única. La plantilla de ECS pide una tarea por servicio. Un reemplazo puede dejar una ventana sin atención. Mediría el tiempo hasta recuperar una consulta completa, comprobaría grupos de destino y probaría restauración de datos. Para justificar redundancia compararía coste adicional y duración de interrupción tolerada por recepción.

**26. ¿Cómo detectarías que un indicador engaña?** Las tasas constantes se retiraron del tablero. Ahora contrastaría el conteo SQL con la [API](../../produccion/microservices/devices-service/app/main.py) y la pantalla. Dos donaciones entre siete equipos activos equivalen a 28,6 %. El cálculo es acumulado. Para atribuir impacto social haría falta verificar el uso con el receptor.

**27. ¿EcoRAEE utiliza aprendizaje automático?** Edmonds-Karp resuelve flujo máximo con capacidades dadas. Para pronosticar llegadas futuras propondría usar históricos por centro y semana, comparar con un promedio móvil y medir error absoluto medio en semanas posteriores al entrenamiento. Rechazaría el modelo si empeora el pronóstico base. La autorización de destino seguiría sometida a RN-04.

**28. ¿Cuándo justificarías Big Data?** Evaluaría volumen de fotos, velocidad de eventos y variedad de fuentes. Empezaría midiendo retraso de informes y efecto sobre las transacciones. Si la analítica compite con recepción, propondría exportar históricos a almacenamiento separado, particionar por fecha y controlar acceso y retención. Usar varios almacenes por sí solo aporta poca evidencia sobre la escala.

**29. ¿Qué harías sin internet en un centro?** Como ampliación edge, registraría localmente una recepción provisional con identificador único, fecha, centro y foto protegida. Al reconectar, sincronizaría por identificador y enviaría conflictos de custodia a revisión. Probaría cortes y reenvíos. CloudFront distribuye contenido cerca del usuario. La captura desconectada requiere lógica y almacenamiento en el centro.

**30. ¿Cómo defenderías Green IT sin exagerar el impacto?** Para el resultado ambiental mediría kilogramos con destino certificado por tipo de tratamiento, evitando contar dos veces un equipo transferido. Para la huella tecnológica mediría almacenamiento por expediente y horas de tareas ociosas. Evaluaría comprimir imágenes conservando legibilidad y requisitos de auditoría. Estimar emisiones evitadas requeriría definir escenario base y factores de emisión.

**31. ¿Basta con reciclar equipos para decir que aplicamos biomímesis?** Para defenderlo tendría que identificar la estrategia natural que inspiró el diseño y explicar cómo la adapté. Tomaría como modelo el ciclo de nutrientes de un bosque. Una computadora retirada podría aportar memoria compatible a otra en reparación. El sistema tendría que conectar las piezas validadas con las solicitudes del taller y registrar su destino. Es una mejora propuesta. [Ejemplo desarrollado en la guía](GUIA_DEFENSA_ECORAEE.md#biomímesis-y-economía-circular)

**Repregunta. ¿Cómo medirías el resultado?** Seguiría durante 90 días las piezas validadas en un mismo mes. Si se instalaron 12 de 20, la tasa de reutilización fue del 60 %. Comprobaría cada instalación con la orden de reparación. El plazo y las cifras son ejemplos de práctica.

## Semana 16 · Simulacro de defensa

**Caso para el comité.** Tienes cuatro expedientes con acta y cuatro informes en seguimiento. ¿Qué defenderías ante el comité de arquitectura?

1. **Negocio.** Existe una decisión de entrega. El auditor debe poder revisarla sin volver a registrarla.
2. **Información.** Compararía el QR, la fecha, el acta y el identificador del evento antes de atribuir el fallo a un servicio.
3. **Aplicaciones y tecnología.** El registro transaccional y el informe asíncrono pueden discrepar. Verificaría la publicación, la cola, la ejecución de la función y el registro de auditoría.
4. **Gobierno.** Propondría medir informes concordantes sobre cierres revisados. En aquella muestra fue 0 de 4. Es un control de conciliación distinto del KPI-01 de trazabilidad general. Solicitaría repetir la consulta y escalar las diferencias persistentes al responsable del proceso.

Usa la [ficha 08](../notebooklm/08_Pruebas_y_brechas.md) para explicar qué quedó verificado. Después practica estas cinco preguntas.

**Caso.** En una jornada ingresan 40 equipos. Hay 38 cierres con acta y evidencia, 39 equipos con alguna foto válida y 40 intentos iniciales de alta más dos reintentos rechazados por QR. El responsable pide declarar cumplidas todas las metas y ampliar a otro centro.

1. **¿Qué puedes afirmar?** KPI-01 da 38/40 = 95 % si los 40 pertenecen al mismo periodo de seguimiento. Cumple la meta para esa cohorte. Revisaría si los dos pendientes siguen dentro del plazo normal.
2. **¿Qué refutarías?** KPI-04 da 39/40 = 97,5 % con la fórmula de al menos una evidencia. La meta exige ingreso y cierre. Desglosaría ambos momentos, porque una sola foto puede ocultar la falta de acta o evidencia final.
3. **¿Hay duplicados?** Dos intentos rechazados entre 42 intentos representan 4,76 %. Si los 40 QR persistidos son distintos, la duplicidad almacenada es 0 %. Propondría separar ambas mediciones en KPI-02 para distinguir prevención y calidad del inventario.
4. **¿Autorizarías la expansión?** Pediría conciliar el expediente sin evidencia, revisar la causa de los reintentos y comprobar que otro operador recupera los movimientos. Llevaría al ARB una decisión condicionada a esos resultados. Un día de operación tampoco basta para establecer una tendencia.
5. **¿Por qué seis meses si cursaste dieciséis semanas?** El semestre organiza los entregables. La hoja de ruta propone adopción institucional por etapas. Mostraría qué entregó el equipo y qué tendría que validar la institución antes de cada hito. [Hoja de ruta](AEI-03_Semana16_EcoRAEE/D1_Roadmap_Transformacion_EcoRAEE.png)

**Autoevaluación sobre 4 puntos por respuesta.** Suma uno por definir el concepto con tus palabras, uno por relacionarlo con un problema de EcoRAEE, uno por mostrar evidencia concreta y uno por reconocer el límite o proponer una comprobación. Es una pauta de práctica. Para repasar los seis riesgos y los cinco KPI vuelve a la [guía general](GUIA_DEFENSA_ECORAEE.md).
