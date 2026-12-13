# Auditoría de EcoRAEE · Qué se puede afirmar en la defensa

El 13 de diciembre de 2026 pasaron las 20 pruebas automatizadas locales de v005. Consulta el [registro de correcciones y pruebas del navegador](../historial/CORRECCIONES_WEB_V005.md). Las pruebas de Lambda usan simulaciones. En Chrome con Compose y PostgreSQL aislados se registraron equipo, foto, evaluación técnica, traslado, recepción y cierre por donación. Tras iniciar sesión otra vez se recuperó el certificado. Siguen pendientes las pruebas de la cuenta AWS. La numeración CP corresponde al documento de quinto semestre, páginas 18 y 19.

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
