# Auditoría de EcoRAEE · Qué se puede afirmar en la defensa

El 13 de diciembre de 2026 pasaron las diez pruebas de tests/microservices y tests/serverless ejecutadas en Windows con el entorno virtual del repositorio. La suite informó una advertencia de deprecación de Starlette sobre BlockingPortal. Cinco pruebas de servicios usan SQLite temporal, dos calculan la red de Quito en memoria y las tres de Lambda simulan dependencias AWS. El resultado corresponde a esas suites. La tabla siguiente utiliza la numeración del documento de quinto semestre, páginas 18 y 19. Los identificadores internos de versiones anteriores pueden diferir.

Desde la raíz, con las dependencias del entorno de pruebas instaladas en Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/microservices tests/serverless -q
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
| CP-12 Infraestructura | Reconstruir un entorno autorizado con plantillas. | Registrar versión, salidas y pasos manuales, incluidos centro y disparador S3. |
| CP-13 Monitoreo | Relacionar un fallo de prueba con registro, métrica y alarma. | Guardar intervalo y umbral real. |
| CP-14 Trazabilidad | Consultar un mismo QR hasta la entrega final. | El expediente compuesto se prueba localmente. Acreditar destino, fecha, evidencia y receptor en el entorno evaluado. |
| CP-15 Inclusión | Pedir a un usuario simulado que registre una foto y la recupere. | Documentar barrera, cambio y repetición de la tarea. |

## CP-14 · Por qué el historial puede inducir a error

Se reprodujeron las peticiones de los formularios con el cliente de FastAPI, administrador y dos QR ficticios en SQLite temporal. La comparación fue independiente de las diez pruebas automatizadas. El comportamiento de la interfaz se identificó leyendo app.js.

| Recorrido tras el alta | Estados en historial | Evaluaciones | Destinos | Último evento |
|---|---:|---:|---:|---|
| Dos cambios de estado, primero 3 y después 7 | 3 | 0 | 0 | STATE_CHANGED |
| Evaluación y destino mediante sus rutas específicas | 3 | 1 | 1 | FINAL_DESTINATION_RECORDED |

La función de informes busca FINAL_DESTINATION_RECORDED para indicar CERRADO_CERTIFICADO. El cambio a estado 7 por sí solo deja el informe en seguimiento. Esta conclusión procede del código de la función. Queda pendiente reproducir la operación desde el navegador y contrastar PostgreSQL, DynamoDB y el informe en AWS.

## Qué podría cuestionar el tribunal

- RN-02 reserva la evaluación al técnico autorizado. En devices-service/app/main.py también se admite ROL_ADMIN. Se requiere justificar la excepción o ajustar esa regla antes de declarar cumplimiento estricto.
- RN-04 se controla durante la evaluación. La ruta final-destination registra el cierre sin consultar el diagnóstico. Falta comprobar compatibilidad con el tipo de destino. Una pantalla deshabilitada es evidencia insuficiente para probar la regla en todas las rutas.
- Si no hay datos, el tablero puede mostrar 32 equipos y 142,10 kg. Las tasas 65,5 % y 34,5 % son constantes. Para defender un KPI, indicador clave de desempeño, aportar consulta, población, periodo y resultado.
- La plantilla de infraestructura documenta un diseño. La existencia de un recurso en la cuenta, su integración y el impacto social son tres afirmaciones que requieren pruebas diferentes.

**Ficha para completar tras cada ejecución.** Identificador, propósito, fecha, versión, entorno, responsable, precondiciones, datos ficticios, pasos, resultado esperado, resultado observado, evidencia, estado, defecto, corrección y repetición. Si falta el resultado observado, mantener el caso pendiente.
