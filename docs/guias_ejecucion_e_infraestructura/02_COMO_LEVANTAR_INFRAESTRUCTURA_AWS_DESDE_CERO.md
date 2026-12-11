# SECCIÓN 2: CÓMO LEVANTAR LA INFRAESTRUCTURA EN AWS DESDE CERO

Esta guía describe en orden seccionado cómo desplegar **EcoRAEE Cloud** en Amazon Web Services respetando la estrategia de **Costo Cero (\$0.00 USD / mes)** en AWS Free Tier y las medidas de endurecimiento de seguridad.

---

## Parte 2.1 — Arquitectura Base y Prevención de Costos
Antes de desplegar, revisa [`01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md`](../../infrastructure/aws_cloud/01_ARQUITECTURA_AWS_COSTO_CERO_BLUEPRINT.md):
* **Región objetivo:** `us-east-1` (o la seleccionada por el equipo, manteniendo consistencia en `AWS_REGION`).
* **Ahorro crítico:** No se utiliza NAT Gateway (\$32.40 USD/mes). La instancia EC2 opera en subred pública con Security Group restringido y la base RDS PostgreSQL opera en subredes privadas (`PubliclyAccessible: false`) aisladas de Internet.

---

## Parte 2.2 — Paso 1: Desplegar Red, RDS, Bucket S3 Privado e IAM Role (CloudFormation)

La plantilla declarativa se encuentra en [`02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`](../../infrastructure/aws_cloud/02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml).

### Opción A — Por Consola Web de AWS
1. Ingresar a **AWS Console $\to$ CloudFormation $\to$ Create stack**.
2. Seleccionar *Upload a template file* y cargar `02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`.
3. Asignar parámetros:
   * `EnvironmentName`: `prod` (o `dev`).
   * `DBMasterUsername`: `ecoraee_admin`.
   * `DBMasterPassword`: contraseña robusta (mínimo 8 caracteres, no usar contraseñas de desarrollo).
4. Aprobar la creación de recursos IAM (`I acknowledge that AWS CloudFormation might create IAM resources`) y esperar estado `CREATE_COMPLETE`.

### Opción B — Por AWS CLI
```bash
aws cloudformation deploy \
  --template-file infrastructure/aws_cloud/02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml \
  --stack-name ecoraee-cloud-prod \
  --parameter-overrides EnvironmentName=prod DBMasterUsername=ecoraee_admin DBMasterPassword="<PASSWORD_SEGURO>" \
  --capabilities CAPABILITY_NAMED_IAM
```

Al terminar, anota los **Outputs**: `VPCId`, `RDSEndpoint` y `S3BucketName`.

---

## Parte 2.3 — Paso 2: Levantar el Servidor Backend en AWS EC2 con PM2

Conectarse por SSH a la instancia Ubuntu EC2 (`ip-172-31-12-142`) a la que se adjuntó el Instance Profile `EC2InstanceProfile` (`EcoRAEE-EC2-ExecutionRole`):

### 1. Instalar dependencias del sistema, Python y PM2
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip nodejs npm nginx git
sudo npm install -g pm2
```

### 2. Clonar repositorio y configurar entorno virtual
```bash
cd ~
git clone https://github.com/A-Krycek/datos-.git
cd datos-/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configurar variables obligatorias de producción (`backend/.env`)
En producción (`ENVIRONMENT=production`), el backend bloquea el arranque si falta alguna de estas variables:
```env
ENVIRONMENT=production
DATABASE_URL=postgresql://ecoraee_admin:<PASSWORD_RDS>@<RDS_ENDPOINT>:5432/ecoraee_db
SECRET_KEY=<CLAVE_ALEATORIA_MINIMO_32_CARACTERES>
AWS_REGION=us-east-1
S3_BUCKET_NAME=<OUTPUT_S3BucketName_DE_CLOUDFORMATION>
CORS_ORIGINS=https://tu-dominio-o-cloudfront.example.edu
```

### 4. Iniciar y persistir FastAPI/Uvicorn bajo PM2 (solo en localhost:8000)
```bash
pm2 start ./venv/bin/uvicorn --name "ecoraee" -- backend.app.main:app --host 127.0.0.1 --port 8000
pm2 save
pm2 startup
```
*(Ver reporte operativo detallado en [`03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md`](../../infrastructure/aws_cloud/03_REPORTE_EJECUCION_BACKEND_EC2_CON_PM2.md)).*

---

## Parte 2.4 — Paso 3: Configurar Reverse Proxy HTTPS con Nginx (Cerrar Puerto 8000)

Para evitar exponer el puerto `8000` y tráfico HTTP sin cifrar a Internet:
1. Copiar [`04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`](../../infrastructure/aws_cloud/04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf) a `/etc/nginx/sites-available/ecoraee`.
2. Reemplazar `server_name` con el dominio real y emitir certificado gratuito con Let's Encrypt (`sudo certbot --nginx -d tu-dominio`).
3. Habilitar el sitio y reiniciar Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/ecoraee /etc/nginx/sites-enabled/
   sudo nginx -t && sudo systemctl restart nginx
   ```
4. Verificar que en el Security Group de EC2 solo estén abiertos los puertos `80` (redirección a HTTPS) y `443` (HTTPS).

---

## Parte 2.5 — Paso 4: Publicar Frontend SPA en Amazon S3 (Opcional desacoplado)

Aunque el backend ya sirve el frontend en `https://<TU_DOMINIO>/app`, si deseas alojar los estáticos en un bucket S3 separado:
1. Editar `frontend/vanilla/config.js` apuntando `apiBaseUrl` hacia `https://<TU_DOMINIO>/api/v1` y `bucketName` al bucket S3 real.
2. Subir el contenido de `frontend/vanilla/` (`index.html`, `styles.css`, `app.js`, `config.js`, `assets/`) al bucket S3 frontend (o detrás de CloudFront HTTPS para evitar Mixed Content).

---

## Parte 2.6 — Flujo Estándar de Actualizaciones Futuras en EC2
```bash
cd ~/datos- && git pull origin main
pm2 restart ecoraee
pm2 status
pm2 logs ecoraee --lines 50
```
