# Arquitectura en la nube · Decisiones que debe demostrar el grupo

**Recorrido según las plantillas.** El navegador obtiene el portal de CloudFront con origen S3 privado. Las rutas de las cuatro APIs llegan al balanceador de aplicaciones (ALB) que selecciona un grupo de destino por prefijo. Cada servicio ECS Fargate tiene una imagen en ECR y usa PostgreSQL en RDS. Las fotos se guardan en otro bucket S3. Las funciones de informe y auditoría tienen rutas separadas en API Gateway. SQS encola eventos para Lambda y DynamoDB conserva registros de auditoría. La plantilla 04 enlaza el validador S3 al recibir su ARN desde SAM. Verificar el evento en la cuenta.

## Cómo explicar el despliegue observado

En [CloudFront](https://d1h1oapukkaurm.cloudfront.net/) se verificaron la página, el código JavaScript, los estilos y los cuatro prefijos de salud. La ruta pública de cada servicio sigue el patrón `/api/v1/{servicio}/health`. Para atribuir el enrutamiento al balanceador de aplicaciones (ALB), enseña además sus reglas, sus cuatro grupos de destino y el estado de las tareas. Una respuesta correcta por sí sola no acredita la topología interna.

La web solicita el informe en `GET /api/v1/devices/reports/{qr}`. Dispositivos hace la llamada firmada al servicio del informe. Es una ruta distinta de la escritura del destino en PostgreSQL. Si hay acta y el informe indica `EN_SEGUIMIENTO`, aplica la comprobación de la [ficha 08](08_Pruebas_y_brechas.md).

## Preguntas de defensa

**¿Cómo sé que operan los cuatro servicios?** Mostrar la revisión de cada tarea, los cuatro grupos saludables y las respuestas de auth, devices, evidences y network con identidad propia y base conectada. El balanceador devuelve 403 cuando ninguna regla coincide.

**¿Qué puede actualizarse de manera independiente?** Hay cuatro definiciones de tarea e imágenes. El script del equipo publica las cuatro con una etiqueta compartida. Para probar independencia efectiva mostrar una revisión aislada, las otras tres revisiones y una consulta entre servicios antes y después. Los cambios del esquema compartido necesitan compatibilidad.

**¿Qué significa seguridad en este caso?** Diferenciar roles humanos, tareas ECS, usuarios SQL y roles del portal. CloudFront usa lista de prefijos y cabecera de origen. En staging y prod el origen requiere HTTPS. Cada servicio obtiene su token IAM para RDS. API Gateway requiere firma y el backend firma el informe. Contrastar una acción permitida y una denegada por rol en AWS antes de declarar mínimo privilegio efectivo.

**¿Qué demuestra una alerta?** Guardar la hora del evento, la entrada de registro, la métrica y el estado de la alarma. Las alarmas ALB 5xx y CPU RDS observan cosas distintas. Un error 401 de inicio de sesión no debería contarse como error 5xx del balanceador. Identificar también cola de fallos y errores Lambda.

**¿Qué pasa al superar el 70 % de CPU?** La plantilla 04 configura una política de seguimiento de objetivo por cada uno de los cuatro servicios de Amazon Elastic Container Service (ECS). El indicador es la utilización media del procesador (CPU). Con mínimo 1 y máximo 1 no hay espacio para sumar tareas. Para demostrar crecimiento hay que autorizar el costo, revisar conexiones a la base, ampliar el máximo y observar tareas y métricas en una prueba controlada. El balanceador distribuye las solicitudes entre destinos saludables.

**¿Qué se respalda?** La plantilla declara PostgreSQL 16.16 en db.t3.micro, almacenamiento gp3 y retención de un día. Contrasta región, versión, costo y restauración en la cuenta. Las evidencias están en otro recurso, S3. Una copia de la base por sí sola no restaura las fotografías.

**¿Dónde se genera el QR?** En el navegador con archivos estáticos del portal. La etiqueta sigue funcionando mientras el dominio apunte a la aplicación y conserve el identificador. La consulta del expediente necesita conexión y acceso autorizado. Una prueba por la ruta local /app/ no demuestra que CloudFront publique la misma versión.

## Disponibilidad y costo con números de práctica

Disponibilidad observada = minutos con operación correcta / minutos observados × 100. Si la consulta completa falló 6 minutos en una prueba de 120, se observó 95 %. Para un objetivo hipotético de 99,9 % en 30 días, el tiempo de caída admisible es 30 × 24 × 60 × 0,001 = 43,2 minutos. Un ensayo de dos horas no demuestra el cumplimiento mensual de un acuerdo de servicio (SLA).

La plantilla declara una tarea deseada por servicio y RDS en una zona. Comparar el tiempo de recuperación observado con el objetivo acordado y la pérdida de registros con la tolerable. Un balanceador no duplica automáticamente tareas ni bases de datos.

| Escenario de cálculo | Datos que debe reunir el equipo |
|---|---|
| Laboratorio durante una jornada | Región, horas de tareas, memoria y CPU solicitadas, horas ALB y RDS, direcciones públicas, objetos, transferencia, invocaciones y logs. |
| Operación mensual | Repetir con horas del mes, volumen de fotos, retención y costo de respaldos. Incluir recursos que sigan activos fuera de las clases. |
| Mayor disponibilidad | Volver a calcular con tareas adicionales y base redundante. Justificar la diferencia frente al tiempo de atención perdido. |

Para cada partida usar cantidad × precio por unidad de la región y fecha elegidas. Sumar, registrar moneda y dividir por equipos procesados si se conoce ese volumen. Separar créditos del costo bruto. La evidencia histórica EC2/PM2 explica una etapa previa. Para acreditar el despliegue actual usar registros de los stacks, tareas y pruebas de esta versión.
