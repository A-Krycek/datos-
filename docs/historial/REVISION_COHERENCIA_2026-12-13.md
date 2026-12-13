# EcoRAEE Cloud · Revisión de coherencia del 13 de diciembre de 2026

> El informe inicial describe la versión 2966ca3. Consulta el seguimiento al final para identificar los cambios posteriores. Los inventarios CSV del equipo se conservan localmente.

**Decisión para el Grupo 8.** Se puede estudiar con las 31 fuentes seleccionadas usando las precisiones de este informe. Antes de grabar el ciclo completo hay que resolver la diferencia entre lo que anuncia el portal y lo que persiste la base de datos. La evidencia local actual tampoco acredita el despliegue en AWS.

[Fuentes de NotebookLM](../notebooklm/INDICE_DE_FUENTES.md) · [Documento rector](../../docs/Proyecto_Integrador_Quinto_Semestre.pdf)

## 1. Qué se comprobó con un equipo ficticio

La [ficha de recorrido](../notebooklm/02_Recorrido_API_y_pantallas.md) enumera operaciones válidas de la API. Los formularios de evaluación y cierre siguen otro recorrido. Para aislar la diferencia se replicaron las solicitudes con el cliente de pruebas de FastAPI, rol administrador, dos códigos QR distintos, SQLite temporal y auditoría local. Se consultaron las tablas por identificador de dispositivo. La revisión de JavaScript fue estática.

| Después de dar de alta cada equipo | Respuestas HTTP | Historial | Evaluaciones | Destinos | Eventos posteriores al alta |
|---|---|---:|---:|---:|---|
| A · Dos peticiones a `/{qr}/transition-state` con estados 3 y 7 | 200, 200 | 3 | 0 | 0 | Dos `STATE_CHANGED` |
| B · `/evaluations` con clasificación 4 y reutilización desactivada, después `/final-destination` con receptor y certificado ficticios | 201, 200 | 3 | 1 | 1 | `EVALUATION_RECORDED` y `FINAL_DESTINATION_RECORDED` |

Las rutas de la tabla parten de `/api/v1/devices`. En el caso B, antes de guardar la evaluación válida se intentó aprobar la reutilización con clasificación 4 y se obtuvo 400. El rechazo comprueba una combinación de la regla RN-04. Para comprobar la asignación a beneficiarios falta acordar el catálogo de destinos y probar el cierre incompatible.

**Consecuencia para el video.** El informe de cumplimiento busca `FINAL_DESTINATION_RECORDED` para indicar `CERRADO_CERTIFICADO`. Si solo recibe los eventos de A, indicará `EN_SEGUIMIENTO`. Un historial de tres filas por sí solo resulta insuficiente para probar CP-14. El resultado de Lambda se deduce de la condición del código. En esta reproducción no se invocó AWS.

**Dónde comprobarlo.** [Portal](../../produccion/frontend/vanilla/app.js) líneas 1840 y 2389, [servicio de dispositivos](../../produccion/microservices/devices-service/app/main.py) líneas 169–279 y 622–657, [informe Lambda](../../produccion/serverless/functions/compliance_certificate/handler.py) líneas 60–68.

## 2. Qué corregir antes de declarar cumplimiento

Las responsabilidades son una propuesta para repartir la verificación. RN significa regla de negocio y CP significa caso de prueba. Las referencias se cuentan desde la raíz del [proyecto](../../README.md).

| Prioridad y responsable | Diferencia observada | Prueba que permite cerrar el hallazgo |
|---|---|---|
| Bloqueante · Daniel e Ihair | RN-02, RN-04 y RN-08. El portal guarda observaciones de estado. El contrato de destino pide tipo de destino y carece de un campo para la fecha elegida. La tabla usa la hora de inserción por defecto. | Conectar los dos formularios a sus rutas específicas. Definir el significado de la fecha de confirmación. Recuperar diagnóstico, fecha, receptor, certificado y eventos del mismo QR en otra sesión. |
| Bloqueante · Daniel | En `app.js` 643–734, editar, dar de baja y cambiar estado modifican la copia local sin comprobar el éxito HTTP. El portal ofrece cierre al auditor, pero la transición genérica excluye ese rol. | Ante una respuesta denegada, conservar los datos previos y mostrar el error. Ante éxito, volver a consultar el servidor y repetir tras recargar. |
| Alta · Ihair | RN-02 exige técnico autorizado. La evaluación también acepta administrador. El cambio genérico admite estados 1–8 sin comprobar la secuencia anterior. El destino formal tampoco consulta el dictamen antes de insertar. | Acordar y probar la matriz de roles y transiciones. Exigir diagnóstico compatible y datos de entrega para el cierre por cualquier ruta. Conservar evidencia de rechazo y ausencia de cambios. |
| Alta · Matias y Daniel | RN-03, RN-05 y RN-06. En `app.js` 1944–2012 el traslado actualiza datos del navegador y compara capacidad del centro. Las migraciones carecen de movimientos y detalle. | Probar la transferencia en dos sesiones, capacidad por arista, evidencia del traslado y reversión conjunta de origen y destino ante un fallo. El ejercicio SQL Server corresponde al laboratorio. |
| Alta · Matias | CP-09. `network-service/app/main.py` consulta `arista_red`, ausente de las migraciones. Si la consulta falla o queda vacía emplea el grafo de ejemplo. Además, `app.js` 736–766 tiene respuestas propias de respaldo. | Identificar el origen en la respuesta y en pantalla. En una base de ensayo cambiar una arista del corte, consultar la API y comparar las filas, el cálculo y la pantalla. |
| Alta · Equipo | `devices-service/app/main.py` 95–119 puede sustituir ceros por 32 equipos y 142,10 kg. Las tasas 65,5 % y 34,5 % son constantes. | Probar una base vacía y otra con resultados conocidos. Documentar consulta, período, numerador y denominador de cada indicador. |
| Alta · Ihair | El diagrama de `docs/arquitectura_cloud_parte3/01_*` omite CloudFront y dibuja el evento de S3 como conectado. En la plantilla SAM la función validadora carece de esa asociación. El código comprueba presencia del metadato SHA-256. | Actualizar Lucidchart, comprobar notificación y permiso de invocación, subir una foto de ensayo y correlacionar evento y QR. Para acreditar integridad comparar el hash calculado con una referencia confiable. |

## 3. Qué arquitectura y qué cifras defender

- **Ejecución.** El portal modular abre en `http://127.0.0.1:8080/app/` con Compose por defecto. El puerto 8000 y el script `iniciar_local.ps1` corresponden a la Parte II. El índice de guías llama histórica a toda la guía 01, aunque su primer apartado cubre la versión modular. EC2 con PM2 corresponde al diseño anterior.
- **Nube.** La [plantilla de infraestructura](../../produccion/infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml) declara CloudFront con S3 privado para el portal y un balanceador de aplicaciones para las API. Hay cuatro reglas para autenticación, dispositivos, evidencias y red, en los puertos 8001–8004. La [plantilla SAM](../../produccion/serverless/template.yaml) define tres funciones Lambda y dos rutas de consulta mediante API Gateway. Verificar cada destino y servicio en la cuenta. Una respuesta 200 genérica del balanceador resulta insuficiente.
- **Controles por comprobar.** La plantilla establece `http-only` entre CloudFront y el balanceador y suministra el usuario maestro de la base a las cuatro tareas. En SAM no se observa un autorizador de las rutas de consulta. Revisar estos puntos antes de usar datos reales. Una política por tarea de AWS y un permiso SQL cubren responsabilidades distintas.
- **Datos.** Se contaron 51 declaraciones de tablas en el SQL Server académico de fase 3. Para PostgreSQL se esperan 11 entidades funcionales, una tabla de auditoría y otra de migraciones. La segunda migración declara diez relaciones, incluida `evidencia.id_dispositivo`. Comprobarlas en el catálogo real. Demostrar tercera forma normal requiere analizar también dependencias funcionales.
- **Matemática.** El ejercicio del taller y los dos campus concuerda con las pruebas del servicio. El corte suma 1500 + 1000 + 600 = 3100 kg/semana. En contingencia suma 400 + 1000 + 600 = 2000. La reducción es 35,48 %, equivalente a 35,5 % redondeado a un decimal. La guía manual y la ficha 04 distribuyen el flujo de forma diferente y alcanzan el mismo máximo.
- **Otro grafo.** En [red_logistica_quito.json](../../archivo_academico/math/datasets/red_logistica_quito.json) y su copia, las líneas 37–40 contienen tuplas incompatibles con JSON. Al convertirlas en listas solo en memoria y ejecutar el algoritmo académico se obtuvieron **3000** kg/semana por aristas. Un corte suma 1400 del taller, 1300 del gestor y 300 hacia disposición segura. Si también se imponen las capacidades máximas de nodo mediante separación de entrada y salida, el taller limita su aporte a 1200 y el máximo baja a **2800**. Los 3100 anotados en ese archivo requieren revisión. Conservarlo separado del ejercicio de los campus.
- **Arquitectura empresarial.** En AEI-02, P-05 → OBJ-05 → B-03 → INI-03 explica el problema de localizar evidencias y la iniciativa de vincularlas. AEI-03 incorpora KPI-04. Distinguir «alguna evidencia» de «evidencia de ingreso y de cierre». En 20 equipos, 18 con alguna foto y 12 con ambas etapas representan 90 % y 60 % respectivamente. Son ejemplos. El banco reúne 31 preguntas consecutivas y un simulacro para la semana 16.
- **Innovación.** Se puede defender el predominio institucional de arriba hacia abajo. Para demostrar participación de abajo hacia arriba, documentar quién propuso el cambio, qué se modificó y cómo se evaluó. La biomímesis mediante recuperación de componentes sigue como propuesta. La vista previa de fotos puede demostrarse por separado de su persistencia y su impacto social.
- **Entregas.** El PDF rector, páginas 18–19, llega a CP-15. CP-16 y el resultado 16/16 pertenecen a referencias internas anteriores. La actividad titulada «Proyecto Integrador IV» usa «Parte III» en su cuerpo y exige hasta 10 minutos de video en AWS. El guion de 9 min 30 s deja 30 segundos. El video local de Parte II y el discurso de innovación en inglés son actividades diferentes. El diagrama final en Lucidchart y la grabación en AWS quedan sin verificar.

## 4. Alcance del inventario y control de fuentes

Se inventariaron 640 archivos previos al informe. Se excluyeron metadatos Git, entornos virtuales, dependencias instaladas, cachés de Python y compilaciones SAM. La revisión de contenido se concentró en fuentes vigentes, requisitos, código, migraciones y plantillas. No se revisó visualmente cada imagen ni se ejecutó cada script. Los archivos de entorno y la base local se registraron solo por ubicación y tamaño.

| Grupo | Verificación y resultado |
|---|---|
| 31 fuentes seleccionadas | 23 Markdown coinciden en contenido y orden con sus fuentes tras separar introducciones, procedencia y destinos de enlaces. Los cuatro PDF y dos DOCX tienen copias idénticas. Los dos TXT coinciden con los textos adjuntos. Las 64 referencias a archivos o directorios de GitHub resuelven en los objetos Git locales. |
| 45 fuentes anteriores | Las 45 huellas SHA-256 coinciden con el inventario previo. Tres copias del registro histórico de pruebas en el espacio de trabajo están codificadas en UTF-16. El aviso de lectura UTF-8 del CSV indica cambio de codificación. |
| 189 archivos Markdown | Se detectaron 217 referencias relativas sin destino mediante revisión automática de enlaces en línea. 97 corresponden al archivo del proyecto, 92 al NotebookLM anterior, 24 a entregables, una al registro de reorganización y tres a documentación activa del proyecto. Ninguna en la selección vigente. Se cuentan apariciones, sin validar sitios externos o todas las anclas. |
| Archivos repetidos | 395 archivos comparten contenido en 141 grupos de huellas idénticas, incluidas copias académicas y archivos vacíos. La coincidencia no determina que sobre una copia. |
| Documentos gráficos | Las cinco copias del diagrama entidad-relación extendido carecen de texto extraíble. Pendiente comparar visualmente cardinalidades y claves con el SQL. |

**Enlaces activos por corregir.** En `docs/modulos/frontend/README.md`, líneas 13 y 14, el prefijo correcto es `../../guias_ejecucion_e_infraestructura/`. En `docs/memoria_tecnica/ORDEN_PARTE_III_MICROSERVICIOS_SERVERLESS_AWS.md`, línea 52, usar `../historial/CAMBIOS_PARTE_3_AWS.md`. Para las referencias anteriores conservar los originales y consultar el CSV antes de preparar nuevas ediciones.

## 5. Evidencia y límites de esta revisión

El árbol local `e20ebe6` coincide con el árbol de `origin/main` en `2966ca3`. Las solicitudes 12, 13 y 14 aparecen fusionadas. Desde la raíz del proyecto se ejecutaron estas comprobaciones en PowerShell.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/microservices tests/serverless -q
docker compose -f produccion/docker-compose.yml config --quiet
```

Pasaron cuatro pruebas de servicios y tres de Lambda con una advertencia de deprecación de Starlette. Compose validó la configuración. La reproducción de la sección 1 fue independiente de esas siete pruebas. Quedan pendientes una sesión completa desde navegador con PostgreSQL, la prueba de la cuenta AWS y la comprobación del cuaderno remoto de NotebookLM. Se generaron este informe y dos CSV locales fuera de producción. Los archivos de origen se conservaron.

## Seguimiento posterior a la auditoría

**Parte 1 · Enlaces corregidos el 13 de diciembre de 2026.** Se repararon las rutas de las guías de ejecución local y despliegue AWS en `docs/modulos/frontend/README.md` y la del registro de cambios en `docs/memoria_tecnica/ORDEN_PARTE_III_MICROSERVICIOS_SERVERLESS_AWS.md`. Se comprobaron 140 enlaces relativos en README, CONTRIBUTING, documentación activa y producción. Todos los destinos existen. Los CSV conservan el diagnóstico inicial.

**Parte 2 · Coherencia de las guías y NotebookLM, 13 de diciembre de 2026.** Se actualizaron 13 documentos del proyecto, seis fuentes de estudio y su [índice de lectura](../notebooklm/INDICE_DE_FUENTES.md). Se distinguieron Compose y Parte II, los casos CP-01 a CP-15 y el registro interno CP-16. El diagrama en Markdown muestra CloudFront, las cuatro rutas del balanceador y la notificación de S3 por configurar. Las guías y el guion separan el cambio de estado de la evaluación y del cierre formal. La comparación local de la sección 1 figura en la ficha 08.

Se verificaron 153 referencias relativas de la documentación activa y del material de estudio. Las 23 fuentes Markdown coinciden con el texto de sus guías al separar introducciones, destinos de enlaces y procedencia. Se conservan las 31 fuentes. La revisión es local. Siguen pendientes el cambio funcional del portal, el diagrama externo de Lucidchart, el cuaderno remoto y las pruebas en AWS.

**Parte 3 · Red logística y cálculo matemático, 13 de diciembre de 2026.** Se conservó el archivo de Quito y se añadió la [copia corregida](../../archivo_academico/math/datasets/red_logistica_quito_corregida.json). Las pruebas verifican el corte y el flujo para capacidades de arista (3000) y de arista y nodo (2800 kg/semana).

La migración v003 añade arista_red. El esquema limpio tiene 14 tablas. En desarrollo y pruebas se carga la red de campus en una tabla vacía. En producción se requiere cargar las rutas aprobadas. La [guía por integrante](../../docs/guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md) explica la carga opcional para un laboratorio vacío. Si ya existe una tabla manual incompatible, revisar sus columnas antes de migrar.

El servicio obtiene de la base todas las capacidades y límites de contingencia. Se retiraron las cifras de respaldo del servicio y del portal. La tabla distingue saturación y corte. El diagrama tiene posiciones para la red de campus. Para otras topologías se usa el detalle tabular. En una base PostgreSQL 16 temporal se verificaron instalación en producción sin ejemplos, carga explícita de laboratorio, cambio de 3100 a 2500, contingencia de 2000 e idempotencia. Las diez pruebas de servicios y Lambda pasaron con un aviso de Starlette. Se verificó el renderizado con elementos simulados en Node. No se modificó la instalación activa ni se desplegó en AWS.

Para actualizar una instalación local de Compose con su configuración habitual, desde produccion ejecutar `docker compose up -d --build --wait` y comprobar `docker compose ps -a`. La tarea migrate debe terminar con código 0. Confirmar que schema_migrations contiene 1, 2 y 3. Comparar BASE y CONTINGENCIA en el portal con las filas de arista_red. La validación en RDS de CP-09 sigue pendiente.

## Seguimiento de las etapas 4 a 7 · 13 de diciembre de 2026

Se conectaron los formularios de evaluación y cierre con sus tablas y se aplicó el rol técnico. La migración v004 añade manifiestos, recepción y control de capacidad. El tablero calcula tasas sobre equipos activos. Las plantillas de AWS separan usuarios SQL, restringen el acceso al balanceador y exigen firma para los informes. Se actualizó la validación de fotos y su notificación.

Pasaron 18 pruebas locales. Dos recorridos de Chrome en Compose aislado con PostgreSQL completaron alta, foto, evaluación, traslado, recepción y cierre por donación. El segundo registró dos donaciones entre siete equipos activos. Sigue pendiente la validación en una cuenta AWS, Lucidchart y el cuaderno remoto. El informe inicial se conserva como diagnóstico anterior a estas correcciones.

[Estado modular y comprobaciones](../ESTADO_MODULAR.md)

**Control de enlaces.** Se sustituyeron seis referencias absolutas de Windows en la memoria técnica por rutas relativas a los PDF y la retroalimentación docente. Se contrastaron 200 referencias internas de las guías, producción y este informe con el árbol de Git. Todos los destinos existen. Se excluyeron el resto de documentos históricos, enlaces externos y anclas.
