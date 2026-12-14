# 04. ARQUITECTURA EN LA NUBE (AWS) — DOCUMENTACIÓN DE DECISIONES, EJECUCIÓN Y DEFENSA

> [!NOTE]
> **Vigencia de las cifras:** El escenario **`$0.00 USD/mes`** con `EC2 t3.micro + PM2` que se detalla más abajo corresponde exclusivamente a la **etapa histórica anterior (Parte II)**. Para la **arquitectura final híbrida vigente** (CloudFront + ALB + 4 microservicios ECS Fargate + RDS PostgreSQL 16.16 + Lambda + SQS/SNS + DynamoDB PITR + S3 Lifecycle + roles IAM por integrante), consulta la documentación actualizada en [arquitectura final híbrida](../arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md), [nube, costos y disponibilidad](../notebooklm/06_Nube_costos_y_disponibilidad.md), [plantillas vigentes](../../produccion/infrastructure/aws/) y [operación por estudiante](../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md).

## Archivo de la etapa EC2 y PM2

Las instrucciones, direcciones y estimaciones siguientes documentan el diseño anterior. Para una publicación nueva seguir el procedimiento modular enlazado arriba.

**Asignatura:** Arquitectura en la Nube para Tecnologías de la Información  
**Requisitos Asociados:** `RF-CL-01` a `RF-CL-07`, `RNF-01`, `RNF-02`, `RNF-03`, `RNF-08`, `RNF-09`, `CP-10`, `CP-11`, `CP-12`, `CP-13`  
**Artefactos en el Repositorio:**
* [`infrastructure/aws_cloud/01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md`](../../archivo_academico/infraestructura_historica/aws_cloud/01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md)
* [`infrastructure/aws_cloud/02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`](../../archivo_academico/infraestructura_historica/aws_cloud/02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml)
* [`infrastructure/aws_cloud/03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`](../../archivo_academico/infraestructura_historica/aws_cloud/03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md)
* [`infrastructure/downtime_resilience/guia_practica_downtime_aws.md`](../../archivo_academico/infraestructura_historica/downtime_resilience/guia_practica_downtime_aws.md)
* [`backend/app/routers/evidences.py`](../../versiones_academicas/parte_ii/backend/app/routers/evidences.py) y [`evidence/deployment_logs/pm2_ec2_deployment_evidence.md`](../../archivo_academico/evidence/deployment_logs/pm2_ec2_deployment_evidence.md)

---

## 1. El POR QUÉ de Cada Decisión Cloud

### 1.1 ¿Por qué una arquitectura de Costo Cero ($0.00 USD/mes) sin NAT Gateway ni Load Balancer permanente?
* **Decisión:** Desplegar en **AWS Free Tier**: 1 instancia `EC2 t3.micro` en subred pública, 1 base `RDS PostgreSQL db.t3.micro` en subredes privadas, `S3` para evidencias y frontend estático, y **evitar el uso de NAT Gateway**.
* **Por qué:** Un solo **AWS NAT Gateway** genera un cobro fijo de $\sim\$32.40\text{ USD/mes}$ por hora de existencia más tráfico. Al colocar la API EC2 en la subred pública protegida por Security Groups estrictos y aislar RDS en subredes privadas (`PubliclyAccessible: false`), logramos **seguridad de red completa en $0.00 USD/mes** (`RNF-08`), cumpliendo las restricciones académicas de presupuesto.

### 1.2 ¿Por qué usar IAM Service Roles en EC2 en lugar de Access Keys en `.env`?
* **Por qué (`RF-CL-04` / `RNF-03`):** Guardar `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` en archivos de texto o repositorios Git es una vulnerabilidad crítica. En la plantilla CloudFormation (`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`), adjuntamos `EC2InstanceProfile` con el rol `EcoRAEE-EC2-ExecutionRole`, permitiendo a `boto3` en `evidences.py` obtener credenciales temporales automáticas vía instancia IMDS con permisos estrictos de mínimo privilegio (`s3:PutObject`, `s3:GetObject`, `s3:ListBucket` exclusivamente sobre el bucket de evidencias).

### 1.3 ¿Por qué mantener el Bucket S3 de evidencias 100% privado y entregar imágenes con Presigned URLs?
* **Por qué (`RN-07`):** Las fotografías y actas de dispositivos contienen información operativa auditable que no debe quedar indexada públicamente en Internet. Por eso activamos `BlockPublicAcls`, `BlockPublicPolicy`, `IgnorePublicAcls` y `RestrictPublicBuckets = true` y versionamiento. El backend autenticado genera **Presigned URLs** temporales (expiración de 3600 s en `evidences.py`) solo para roles autorizados.

### 1.4 ¿Por qué migrar Uvicorn a PM2 en la instancia EC2 de producción (`32.200.238.44`)?
* **Por qué:** Como se documentó en `03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`, la instancia Ubuntu (`ip-172-31-12-142`) corría `uvicorn` manualmente (PID `5182`) sin servicio `systemd` configurado. Si la sesión SSH cerraba o el proceso caía, el sistema quedaba fuera de línea. **PM2** garantiza demonio persistente, autorreinicio ante caídas, arranque automático al reiniciar la VM (`pm2 startup` + `pm2 save`) y logs centralizados (`pm2 logs ecoraee`).

### 1.5 ¿Por qué detectar "Mixed Content" en el Frontend desplegado en S3?
* **Por qué:** El frontend publicado en el bucket `ecoraee-frontend-uide` soporta acceso HTTP (`s3-website.us-east-2.amazonaws.com`) y HTTPS. Como el backend en EC2 escucha en HTTP (`http://32.200.238.44:8000`) sin dominio ni certificado SSL TLS terminado en ALB/CloudFront, los navegadores bloquean llamadas `HTTPS -> HTTP`. Se implementó detección inteligente en `app.js` y además se montó la SPA directamente en EC2 (`/app`) bajo el mismo origen HTTP para garantizar conectividad continua.

---

## 2. El CÓMO se Ejecutó Todo (Paso a Paso Real)

1. **Infraestructura como Código (`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml` - `RF-CL-05`, `CP-12`):**
   * **VPC (`EcoRAEEVPC`):** Bloque CIDR `10.0.0.0/16` con 2 subredes públicas (`10.0.1.0/24`, `10.0.2.0/24`), 2 subredes privadas (`10.0.11.0/24`, `10.0.12.0/24`) e `InternetGateway`.
   * **Security Groups Encadenados (`CP-10`):**
     * `BackendSecurityGroup`: Permite entrada TCP `80`, `443` y `8000` desde `0.0.0.0/0`.
     * `DatabaseSecurityGroup`: Permite entrada TCP `5432` **exclusivamente** desde `SourceSecurityGroupId: !Ref BackendSecurityGroup`.
   * **Base de Datos (`PostgreSQLRDSInstance`):** Motor PostgreSQL `16.16` (evolución desde `16.3`), clase `db.t3.micro`, 20 GB `gp3`, backups automáticos (`1` día en laboratorio AWS Free Tier; `7` días recomendados en producción), `PubliclyAccessible: false`.
   * **Almacenamiento e IAM:** Bucket `EvidenciasS3Bucket` privado con versionado + `EC2ExecutionRole` limitado al ARN del bucket y grupo de logs `/aws/ecoraee/*`.
2. **Despliegue Real y Gestión PM2 en EC2 (`32.200.238.44`):**
   * Sincronización vía `git pull origin main` en `~/datos-`.
   * Detención del proceso manual previo (`kill` PID `5182`) tras comprobar ausencia de `ecoraee.service`.
   * Instalación de Node.js/npm/PM2 y arranque:
     ```bash
     pm2 start ./venv/bin/uvicorn --name "ecoraee" -- app.main:app --host 0.0.0.0 --port 8000
     pm2 save && pm2 startup
     ```
3. **Integración S3 en FastAPI (`evidences.py`):**
   * `POST /api/v1/evidences/upload/{codigo_qr}` sube el archivo en `evidencias/{codigo_qr}/{filename}` y retorna la `url_segura` presignada.
   * `GET /api/v1/evidences/list/{codigo_qr}` lista objetos por prefijo y genera URLs temporales de visualización.
4. **Cálculo de Disponibilidad y Resiliencia (`guia_practica_downtime_aws.md`):**
   * Base anual de $525,600\text{ min/año}$ ($365 \times 24 \times 60$).
   * Comparativa de SLAs individuales: EC2 Single Instance ($99.5\% \implies 2,628\text{ min/año}$), RDS Multi-AZ ($99.95\% \implies 262.8\text{ min/año}$), ALB / EC2 Multi-AZ ($99.99\% \implies 52.56\text{ min/año}$).

---

## 3. Posibles Preguntas de los Profesores (Defensa) y Respuestas Clave

1. **¿Cómo protegieron su base de datos Amazon RDS contra accesos desde Internet sin pagar un NAT Gateway?**  
   * **Respuesta:** Ubicamos RDS dentro del `DBSubnetGroup` formado por `PrivateSubnetA` y `PrivateSubnetB` con `PubliclyAccessible: false`, sin ruta hacia el Internet Gateway. Además, en `DatabaseSecurityGroup` configuramos el puerto `5432` aceptando tráfico **únicamente** del `BackendSecurityGroup` (Security Group chaining), logrando aislamiento total sin los $\$32.40\text{ USD/mes}$ de un NAT Gateway.

2. **¿Cómo demuestra que su sistema cumple el principio de Mínimo Privilegio en IAM (`CP-11`)?**  
   * **Respuesta:** En lugar de dar permisos `AmazonS3FullAccess` o usuarios administradores al servidor EC2, el rol `EcoRAEE-EC2-ExecutionRole` en `02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml` restringe explícitamente las acciones a `s3:PutObject`, `s3:GetObject` y `s3:ListBucket` **solo** sobre el ARN específico de `${EvidenciasS3Bucket}`, impidiendo borrar buckets o acceder a otros servicios.

3. **¿Qué es una Presigned URL en Amazon S3 y por qué la utilizan?**  
   * **Respuesta:** Es una URL firmada criptográficamente con las credenciales temporales del servidor/IAM Role que otorga acceso temporal de lectura (en nuestro caso, 1 hora / 3600 segundos en `evidences.py`) a un objeto en un bucket completamente privado, evitando exponer el bucket al público (`RN-07`).

4. **Si una instancia EC2 individual tiene un SLA de 99.5% y S3 Standard de 99.9% en disponibilidad, ¿cuánto downtime máximo anual representa EC2 individual y cómo lo mejorarían?**  
   * **Respuesta:** Con $99.5\%$ de disponibilidad, la indisponibilidad es $(1 - 0.995) \times 525,600\text{ min} = 2,628\text{ minutos/año}$ ($43.8\text{ horas}$). Para escalar a producción crítica (`RNF-02`), proponemos desplegar al menos 2 instancias EC2 en distintas Zonas de Disponibilidad detrás de un Application Load Balancer (`ALB`) y RDS Multi-AZ, elevando el SLA de cómputo al $99.99\%$ ($52.56\text{ min/año}$).

5. **¿Qué pasó con el proceso de FastAPI en su instancia EC2 y por qué eligieron PM2 sobre `systemd`?**  
   * **Respuesta:** Inicialmente el backend corría manualmente con `uvicorn` (PID 5182) y no había unidad `ecoraee.service` creada. Al implementar PM2 logramos en un solo comando envolver el binario `./venv/bin/uvicorn`, obtener reinicio automático ante fallos, monitoreo de RAM/CPU (`pm2 status`), visualización rápida de logs (`pm2 logs`) y persistencia del sistema con `pm2 startup`.

6. **¿Por qué su plantilla de CloudFormation incluye dos subredes públicas y dos subredes privadas si el costo cero usa solo 1 EC2 y 1 RDS Single-AZ?**  
   * **Respuesta:** Amazon RDS exige obligatoriamente que un `DBSubnetGroup` abarque **al menos dos Zonas de Disponibilidad (AZ)** distintas al momento de crearse, incluso para despliegues Single-AZ. Además, deja la topología preparada para escalar horizontalmente (`RNF-05`) sin rediseñar la VPC.

7. **¿Qué es el error de "Mixed Content" que ocurrió entre S3 y EC2 y cómo lo resolvieron?**  
   * **Respuesta:** Ocurre cuando el usuario abre el sitio estático de S3 por `https://` y el JavaScript intenta consumir la API en EC2 por `http://32.200.238.44:8000`; el navegador bloquea la petición por seguridad. Lo mitigamos con un detector automático en `checkHealth()` que alerta y redirige al endpoint HTTP de S3 Website, además de montar la SPA en `/app` directamente en el backend EC2.

8. **¿Qué significa que su arquitectura sea "Reproducible" (`RNF-09` / `CP-12`)?**  
   * **Respuesta:** Que cualquier evaluador puede recrear exactamente la misma red VPC, subredes, reglas de firewall, base PostgreSQL, bucket S3 e IAM Role desde cero ejecutando la plantilla declarativa `02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml` sin pasos manuales ocultos, y levantar la aplicación ejecutando `pip install -r requirements.txt` + `uvicorn`.

9. **¿Qué pasa si la conexión hacia AWS S3 falla o hay restricción de credenciales entre cuentas (`AccessDenied`)?**  
   * **Respuesta:** En el endpoint `/evidences/upload/{qr}` capturamos `ClientError` devolviendo un código HTTP controlado y en el frontend `app.js` implementamos una tolerancia a fallos con persistencia local (`FileReader` / `_persistLocalEvidence`) para que la demostración operativa no colapse ante errores de red.

10. **¿Cómo implementan la observabilidad y monitorización (`RF-CL-06` / `CP-13`)?**  
    * **Respuesta:** Mediante tres capas: 1) Endpoint `/health` de FastAPI monitoreado por el balanceador y el frontend; 2) Permisos de envío de logs hacia Amazon CloudWatch Logs (`/aws/ecoraee/*`) definidos en el rol IAM de CloudFormation; y 3) Bitácora en tiempo real de salida estándar y errores administrada por `pm2 logs ecoraee`.
