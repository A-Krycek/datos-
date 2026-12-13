# Arquitectura en la nube · Decisiones que debe demostrar el grupo

**Recorrido.** El navegador obtiene el portal de CloudFront con origen S3 privado. Las rutas de las cuatro APIs llegan al balanceador de aplicaciones (ALB) que selecciona un grupo de destino por prefijo. Cada servicio ECS Fargate tiene una imagen en ECR y usa PostgreSQL en RDS. Las fotos se guardan en otro bucket S3. Las funciones de informe y auditoría tienen rutas separadas en API Gateway. SQS encola eventos para Lambda y DynamoDB conserva registros de auditoría. El disparador de validación de fotos requiere configuración y prueba.

## Preguntas de defensa

**¿Cómo sé que operan los cuatro servicios?** Mostrar la revisión de cada tarea, los cuatro grupos saludables y las respuestas de auth, devices, evidences y network con identidad propia y base conectada. El balanceador devuelve 200 genérico en su ruta predeterminada. Eso comprueba que respondió, pero faltan las cuatro comprobaciones de servicio.

**¿Qué puede actualizarse de manera independiente?** Hay cuatro definiciones de tarea e imágenes. El script del equipo publica las cuatro con una etiqueta compartida. Para probar independencia efectiva mostrar una revisión aislada, las otras tres revisiones y una consulta entre servicios antes y después. Los cambios del esquema compartido necesitan compatibilidad.

**¿Qué significa seguridad en este caso?** Distinguir permisos humanos, permisos de las tareas de AWS, cuentas SQL y roles dentro de la aplicación. Para una prueba de mínimo privilegio comparar una lectura autorizada con una acción fuera del alcance autorizado en un entorno de ensayo. Revisar los puntos pendientes de la plantilla, en especial HTTP desde CloudFront al ALB, privilegios SQL compartidos y autorización de las consultas serverless. Usar datos sintéticos.

**¿Qué demuestra una alerta?** Guardar la hora del evento, la entrada de registro, la métrica y el estado de la alarma. Las alarmas ALB 5xx y CPU RDS observan cosas distintas. Un error 401 de inicio de sesión no debería contarse como error 5xx del balanceador. Identificar también cola de fallos y errores Lambda.

## Disponibilidad y costo con números de práctica

Disponibilidad observada = minutos con operación correcta / minutos observados × 100. Si la consulta completa falló 6 minutos en una prueba de 120, se observó 95 %. Para un objetivo hipotético de 99,9 % en 30 días, el tiempo de caída admisible es 30 × 24 × 60 × 0,001 = 43,2 minutos. Un ensayo de dos horas no demuestra el cumplimiento mensual de un acuerdo de servicio (SLA).

La plantilla declara una tarea deseada por servicio y RDS en una zona. Comparar el tiempo de recuperación observado con el objetivo acordado y la pérdida de registros con la tolerable. Un balanceador no duplica automáticamente tareas ni bases de datos.

| Escenario de cálculo | Datos que debe reunir el equipo |
|---|---|
| Laboratorio durante una jornada | Región, horas de tareas, memoria y CPU solicitadas, horas ALB y RDS, direcciones públicas, objetos, transferencia, invocaciones y logs. |
| Operación mensual | Repetir con horas del mes, volumen de fotos, retención y costo de respaldos. Incluir recursos que sigan activos fuera de las clases. |
| Mayor disponibilidad | Volver a calcular con tareas adicionales y base redundante. Justificar la diferencia frente al tiempo de atención perdido. |

Para cada partida usar cantidad × precio por unidad de la región y fecha elegidas. Sumar, registrar moneda y dividir por equipos procesados si se conoce ese volumen. Separar créditos del costo bruto. La evidencia histórica EC2/PM2 explica una etapa previa. Para acreditar el despliegue actual usar registros de los stacks, tareas y pruebas de esta versión.
