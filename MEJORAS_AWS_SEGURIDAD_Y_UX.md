# EcoRAEE · Cambios de despliegue, datos y registro de equipos

Estado: cambios locales en la copia integradora. No se ha reiniciado EC2, modificado IAM ni migrado una base real. No se eliminaron archivos históricos. Los reportes de PM2 anteriores describen la configuración de su fecha.

## EC2: monolito FastAPI detrás de Nginx

El [archivo PM2](ecosystem.config.js) inicia **fastapi run**, escucha en loopback y reactiva el proceso ante fallos. El servidor ASGI sigue siendo una dependencia interna del CLI. Los contenedores ECS son otro despliegue; PM2 no gestiona Fargate.

Desde la raíz de la versión instalada en EC2, crear .venv con Python 3.12 e instalar backend/requirements.txt. Usar un archivo .env de la raíz legible solo por el usuario del servicio (modo 600), o inyectar configuración en el proceso. Configurar SECRET_KEY aleatoria de al menos 32 caracteres, DATABASE_URL de RDS, AWS_REGION, S3_BUCKET_NAME y CORS_ORIGINS. Instalar la CA de RDS para libpq (ruta estándar o PGSSLROOTCERT exportada); usar el nombre DNS del certificado, no una IP. El monolito exige verify-full en producción. No incluir contraseñas en comandos de PM2.

Conservar la definición previa del proceso para reversión. Durante la ventana de cambio, detener la instancia antigua que ocupa el puerto y arrancar desde el directorio del release:

~~~sh
pm2 startOrRestart ecosystem.config.js --only ecoraee --update-env
pm2 describe ecoraee
curl --fail http://127.0.0.1:8000/health
~~~

Verificar la ruta del ejecutable FastAPI en PM2 y probar login y una lectura a través de HTTPS. Solo entonces ejecutar pm2 save. Si el usuario del servicio aún no tiene unidad de arranque, ejecutar pm2 startup y aplicar el comando específico que devuelva. No usar el seed de desarrollo en producción.

## Seguridad y permisos

- Se retiraron claves JWT y contraseñas por defecto del código operativo y de Compose; las claves de las pruebas son fixtures. En ECS la contraseña llega desde Secrets Manager en ejecución, no en la URL visible de la definición de tarea. Rotar secretos previamente expuestos; modificar código no revoca credenciales previas.
- La API mantiene parámetros enlazados para valores SQL y una lista cerrada para columnas y dirección de ordenación. Normalizar textos no sustituye los parámetros SQL.
- El bucket del frontend de Parte III bloquea acceso público. CloudFront accede por OAC con SourceArn de una sola distribución. El sitio sigue siendo público; los objetos ya no son públicos directamente. /api/* pasa al ALB sin caché. El tramo CloudFront–ALB conserva el listener HTTP existente: para cifrado extremo a extremo falta un certificado y nombre DNS de origen compatibles.
- [Roles del equipo](infrastructure/aws_cloud/05_roles_equipo.yaml): Daniel puede listar y publicar en el bucket del frontend; Ihair puede consultar los streams del grupo de logs indicado; Matias puede conectar únicamente como el usuario y recurso RDS indicados. Pasar ARN de identidad o rol federado específico para cada relación de confianza, no la raíz de la cuenta. Configurar el usuario PostgreSQL con rds_iam y GRANT sobre el esquema requerido, no como propietario maestro. El rol de diagnóstico no despliega infraestructura. **Crear estos roles no restringe permisos previos**: inventariar asignaciones y retirarlas después de verificar el acceso de reemplazo.

## Datos y experiencia de registro

- Alta y edición limpian extremos de los textos; las series se guardan en mayúsculas. Se conserva el caso del QR para no romper identificadores históricos. No se reescribieron series existentes.
- El formulario de equipos usa un diálogo ancho, desplazamiento en el cuerpo, pie visible y una columna en pantallas pequeñas.
- En el modelo académico SQL Server, UBICACION determina el centro. Guardar ambos en INVENTARIO permite contradicciones. La [variante de inventario en 3FN](database/sql_server/inventario_3fn_v2.sql) crea una tabla separada: registra ubicación o centro sin ubicación, nunca ambos. Verifica incompatibilidades antes de copiar y conserva IDs y tabla original. Ejecutar una vez sobre una copia, comparar los registros y adaptar lectores/escritores antes de cambiar la tabla activa. No ejecutar T-SQL en RDS PostgreSQL. No constituye certificación de 3FN del esquema completo: requiere validar las dependencias funcionales del dominio.

## Comprobaciones

Suite local: 13 pruebas aprobadas, 18 advertencias. Ruff sin hallazgos. Se verificaron limpieza de QR y serie en ambos modelos y sintaxis YAML de las plantillas. No se ejecutaron CloudFormation, SQL Server ni PM2 en EC2. La política de Windows bloqueó el lanzador fastapi.exe del entorno temporal; el proceso Linux no se da por validado.
