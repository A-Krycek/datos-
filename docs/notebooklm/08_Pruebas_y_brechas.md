# Auditoría de EcoRAEE · Qué se puede afirmar en la defensa

**13 de diciembre de 2026 · Base 394a3d0 y etiquetas QR.** Pasaron las 27 pruebas de pytest con 18 advertencias. El ensayo de navegador se ejecutó por separado. Ruff y la comprobación de sintaxis de JavaScript pasaron. Las cifras anteriores de 20 y 22 corresponden a revisiones previas a las pruebas de fechas de Ecuador. Los diez casos seleccionados en otro ensayo son un subconjunto. El recorrido en Chrome con PostgreSQL aislado incluyó alta, foto, evaluación, traslado, recepción y cierre por donación. Las pruebas automatizadas de Lambda usan servicios simulados.

Consulta el [registro de v005](../historial/CORRECCIONES_WEB_V005.md) y la [revisión posterior](../historial/AUDITORIA_Y_CORRECCIONES_SEGURIDAD_2026-12-13.md). Los casos CP de esta tabla corresponden al documento de quinto semestre, páginas 18 y 19. Los atajos del portal pueden tener otra etiqueta. Por ejemplo, CP-04 en el portal abre la baja y en el documento pide comprobar referencias.

Desde la raíz, con las dependencias del entorno de pruebas instaladas en Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

| Caso de prueba | Qué hacer | Alcance y evidencia que conservar |
|---|---|---|
| CP-01 Roles | Repetir una operación con un rol admitido y uno restringido. | Hay prueba local de autorización. Contrastar toda la matriz, especialmente técnico y administrador. |
| CP-02 Registro | Crear lote y equipo, adjuntar foto e intentar reutilizar QR. | Hay pruebas locales de dispositivos y evidencias. Guardar expediente recargado y conflicto por duplicado. |
| CP-03 Estados | Intentar una secuencia válida y otra prohibida. | Comparar historial antes y después. Exigir prueba de rechazo y conservación del estado. |
| CP-04 Referencias | Probar una referencia inválida en base aislada. | Guardar restricción y rechazo PostgreSQL. SQLite usa otra ruta de migración. |
| CP-05 Transferencia | Provocar fallo entre salida y entrada. | Guardar saldos y reversión, indicando si corresponde al ejercicio SQL Server o a la aplicación. |
| CP-06 Índices | Repetir una consulta con el mismo conjunto de datos. | Comparar lecturas, planes y tiempos, conservando igualdad de resultados. |
| CP-07 Flujo | Comparar la solución de red con el cálculo manual. | La prueba local valida 3100 y 2000 en los dos escenarios. |
| CP-08 Corte | Identificar aristas que cruzan la partición y sumar sus capacidades. | La demostración manual está en 04. Comparar con el resultado del servicio. |
| CP-09 Datos reales de red | Confirmar filas leídas en RDS y modificar una capacidad en un entorno de ensayo. | Probado en PostgreSQL 16 local con datos sintéticos. Pendiente verificar RDS. |
| CP-10 Conectividad | Registrar desde CloudFront y recuperar desde RDS. | Obtener evidencias del entorno y restricciones de red. |
| CP-11 Permisos | Comparar acceso autorizado y denegación con identidad de pruebas. | Guardar acción, alcance y resultado sin credenciales. |
| CP-12 Infraestructura | Reconstruir un entorno autorizado con plantillas. | Registrar versión, salidas y pasos manuales, incluidos el alta de centros y la comprobación del evento de S3. |
| CP-13 Monitoreo | Relacionar un fallo de prueba con registro, métrica y alarma. | Guardar intervalo y umbral real. |
| CP-14 Trazabilidad | Consultar un mismo QR hasta la entrega final. | El expediente compuesto se prueba localmente. Acreditar destino, fecha, evidencia y receptor en el entorno evaluado. |
| CP-15 Inclusión | Pedir a un usuario simulado que registre una foto y la recupere. | Documentar barrera, cambio y repetición de la tarea. |

## Prueba de lectura de la etiqueta

En Chrome con PostgreSQL aislado se guardó un equipo con foto y se leyó el QR de su ficha. Para dos identificadores distintos, ZXing verificó por separado pantalla, PNG y PDF. El lector de la aplicación recuperó el expediente desde una foto y desde vídeo simulado. También se probó la denegación de cámara, el cierre de la captura, un archivo ilegible y un enlace externo.

La vista móvil de 390 píxeles y la raíz HTTPS se simularon en local. Siguen pendientes la cámara física, la impresión en papel y el dominio de AWS actualizado. Si el portal ya encuentra el equipo pero el informe de cierre difiere, aplica el diagnóstico CP-14. Escanear confirma la referencia al expediente y deja pendiente la conciliación de los eventos.

## Qué se observó realmente en AWS

| Comprobación | Resultado del 13 de diciembre | Qué queda por demostrar |
|---|---|---|
| CloudFront y las cuatro API | La portada, app.js y styles.css coincidieron con la versión de aquella comprobación. Falta comprobar la publicación de la mejora QR. Los cuatro servicios indicaron estado saludable y conexión a base de datos. | Confirmar en la cuenta tareas, grupos de destino, motor de base, permisos y alarmas. |
| Primera sesión de auditoría | La interfaz mostró 32 equipos, 5 lotes, 3 centros, 0 traslados y 12 equipos con foto registrada. Se abrió una imagen y se consultó el expediente compuesto. | Es una observación puntual. No se comprobó la lectura de las 12 fotos ni el origen institucional de los datos. |
| CP-07 y CP-08 | Flujo y corte coincidieron en 3100 y 2000 kg/semana según el escenario. La red incluía datos de ejemplo. | CP-09 exige contrastar las capacidades con su fuente autorizada. |
| CP-14 | Los cuatro QR con destino tenían acta y estado TRAZABILIDAD_CERRADA. Para los mismos identificadores, los cuatro informes respondieron HTTP 200 y EN_SEGUIMIENTO. Cada uno incluía EVIDENCE_UPLOADED y EVIDENCE_VERIFIED. | Ninguno de esos cuatro informes contenía FINAL_DESTINATION_RECORDED. No se ha aislado la causa. |
| Segunda consulta | La parte pública respondió. La sesión privada recibió HTTP 401. | No se pudo volver a medir la discrepancia. Se desconoce si persiste o ya se corrigió. |

### Cómo defender el caso de los cuatro informes

**¿Cómo puede responder 200 y seguir incompleto?** El servicio entregó el informe solicitado. El contenido refleja los eventos que pudo leer. Confirmar la operación de negocio y entregar el evento son pasos independientes. En [Dispositivos](../../produccion/microservices/devices-service/app/main.py) se confirma la transacción antes de publicar. El [generador del informe](../../produccion/serverless/functions/compliance_certificate/handler.py) busca el evento de cierre.

1. Matias contrasta el mismo QR en dispositivo, historial_estado, destino_final y auditoria_eventos. Verifica el identificador del evento y su modo de entrega.
2. Ihair revisa [la publicación](../../produccion/microservices/shared/events.py). El modo local indica que no se configuró una URL de cola en ese proceso. local_fallback indica un error de envío. sqs indica que se completó la llamada a la cola. En este último caso revisa el procesamiento Lambda, la cola de fallos y la fila en DynamoDB. Si falta la fila de auditoría original, consulta también los registros de la aplicación.
3. Daniel vuelve a consultar el informe del mismo QR. Para aceptar el caso, comprueba que el acta, el evento de cierre y el informe CERRADO_CERTIFICADO correspondan al mismo equipo sin duplicar destinos. Registrar fecha, versión y resultado.

En la simulación local con dos eventos fotográficos se obtuvo EN_SEGUIMIENTO. Al añadir FINAL_DESTINATION_RECORDED se obtuvo CERRADO_CERTIFICADO. Este ensayo verifica la regla del informe. La entrega efectiva del evento en AWS sigue abierta.

## CP-14 · Diagnóstico anterior a la corrección, revisión 2966ca3

Se reprodujeron las peticiones de los formularios con el cliente de FastAPI, administrador y dos QR ficticios en SQLite temporal. La comparación fue independiente de las diez pruebas automatizadas. El comportamiento de la interfaz se identificó leyendo app.js.

| Recorrido tras el alta | Estados en historial | Evaluaciones | Destinos | Último evento |
|---|---:|---:|---:|---|
| Dos cambios de estado, primero 3 y después 7 | 3 | 0 | 0 | STATE_CHANGED |
| Evaluación y destino mediante sus rutas específicas | 3 | 1 | 1 | FINAL_DESTINATION_RECORDED |

La función de informes busca FINAL_DESTINATION_RECORDED para indicar CERRADO_CERTIFICADO. Desde v004 la ruta genérica rechaza el salto al estado 7. El cierre del portal usa final-destination. Falta demostrar la entrega del evento a Lambda en la cuenta.

## Qué podría cuestionar el tribunal

- RN-02. El técnico evalúa. El administrador recibe 403 al intentar emitir el dictamen.
- RN-04. El servicio vuelve a leer el último dictamen al cerrar y rechaza destinos incompatibles. Probar donación con equipo no recuperable y esperar 409.
- El tablero agrega dispositivos activos desde el inicio. Con una donación entre seis activos muestra 16,7 %. Con dos entre siete muestra 28,6 %. Una base vacía da cero. Estos resultados de laboratorio permiten explicar la fórmula y no acreditan adopción institucional.
- La plantilla de infraestructura documenta un diseño. La existencia de un recurso en la cuenta, su integración y el impacto social son tres afirmaciones que requieren pruebas diferentes.

**Ficha para completar tras cada ejecución.** Identificador, propósito, fecha, versión, entorno, responsable, precondiciones, datos ficticios, pasos, resultado esperado, resultado observado, evidencia, estado, defecto, corrección y repetición. Si falta el resultado observado, mantener el caso pendiente.
