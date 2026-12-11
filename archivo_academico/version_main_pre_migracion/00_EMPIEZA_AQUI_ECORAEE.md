# EcoRAEE: mapa del proyecto y ejecución

Este es el punto de entrada de la copia integradora. **No se han movido ni eliminado los entregables**: sus rutas y versiones anteriores sirven para demostrar la evolución ante los profesores. El resto de carpetas del directorio padre son copias, materiales de apoyo, archivos comprimidos o trabajos de otras aplicaciones; no se deben mezclar al ejecutar EcoRAEE.

## Qué es cada cosa

| Necesidad | Lugar | Función |
|---|---|---|
| Requisitos oficiales | [Proyecto integrador](docs/Proyecto_Integrador_Quinto_Semestre.pdf) | Consigna general y criterios de evaluación. |
| Resumen del producto | [README](README.md) y [memoria](DOCUMENTACION_GENERAL_ECORAEE_MASTER.md) | Presentación y decisiones del equipo. |
| Historial verificable | [Bitácora](BITACORA_CONTEXTO_Y_DECISIONES.md), [historial](HISTORIAL_CAMBIOS_Y_ERRORES.md) y [revisión](VERIFICACION_GIT_Y_CONSIGNAS_NUBE.md) | Cambios, pruebas y limitaciones; no sustituyen los entregables. |
| Aplicación local sencilla | [backend](backend/), [frontend](frontend/vanilla/) | FastAPI, SPA y SQLite; útil para una demo rápida. |
| Arquitectura separada | [microservices](microservices/), [docker-compose](docker-compose.yml) | Auth, Devices, Evidences, Network, PostgreSQL y gateway en puerto 8080. |
| Funciones AWS | [serverless](serverless/) | Lambda, SQS, DynamoDB y certificados; no son imprescindibles para la demo local. |
| Infraestructura AWS | [infrastructure/aws_cloud](infrastructure/aws_cloud/) | Plantillas y scripts para las dos variantes: EC2/PM2 y ECS. |
| Entregables por materia | [documentación](docs/documentacion_por_materia/), [datos](database/), [matemáticas](math/), [innovación](innovation/) y [arquitectura empresarial](docs/arquitectura_empresarial/) | Evidencia académica. Conservar originales y correcciones. |
| Diagramas cloud entregados | [arquitectura cloud Parte I](docs/arquitectura_cloud_parte1/) | PDF inicial y PDF corregido, ambos conservados. |

## Ejecución local rápida: una sola API

En la raíz de **esta** carpeta, con Python 3.12 y PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example .env
```

Editar `.env`: asignar una `SECRET_KEY` aleatoria de al menos 32 caracteres; mantener `ENVIRONMENT=development`, `DATABASE_URL=sqlite:///./ecoraee_dev.db` y `S3_BUCKET_NAME=` vacío para guardar las fotos localmente. Después:

```powershell
.\.venv\Scripts\python -m backend.scripts.seed_dev --password "elige-una-clave-local"
.\.venv\Scripts\fastapi run backend/app/main.py --host 127.0.0.1 --port 8000
```

Abrir `http://127.0.0.1:8000/app/`, entrar como `admin_sys` con la clave elegida, registrar un equipo y una foto. API: `/docs`; salud: `/health`. Desde otra terminal en la raíz: `.\.venv\Scripts\python -m pytest -q`.

En Linux/macOS, activar `.venv/bin/activate`, copiar el ejemplo a `.env` y ejecutar los mismos módulos con `python`; el ejecutable FastAPI será `.venv/bin/fastapi`.

## Arquitectura completa local: Docker Compose

Requiere Docker Engine. Copiar `.env.microservices.example` a `.env` en la raíz y asignar `POSTGRES_PASSWORD` y `SECRET_KEY` (32+ caracteres). El archivo `.env` no se versiona. Ejecutar desde esta carpeta:

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

Abrir `http://127.0.0.1:8080/app/`. Puerto 8080: gateway; 8001–8004: servicios; 5432: PostgreSQL. Los últimos cinco se publican solo en loopback. La base de Compose es independiente de SQLite. Para detener sin borrar datos: `docker compose stop`. No usar `down -v` si se quiere conservar el volumen.

La suite de pruebas automatizadas usa SQLite temporal y dobles de AWS; **no equivale** a una prueba de Compose. Ver [resultados observados](VERIFICACION_GIT_Y_CONSIGNAS_NUBE.md).

## AWS: elegir la variante antes de ejecutar

| Variante | Documentos principales | Estado |
|---|---|---|
| EC2 + PM2 + RDS + S3 | [plantilla EC2](infrastructure/aws_cloud/02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml), [ecosystem PM2](ecosystem.config.js), [mejoras](MEJORAS_AWS_SEGURIDAD_Y_UX.md) | Para el backend monolítico. Revisar parámetros, costos y red antes de desplegar. |
| ECS + microservicios + serverless | [plantilla ECS](infrastructure/aws_cloud/04_cloudformation_microservices_ecs.yaml), [SAM](serverless/template.yaml), [scripts](infrastructure/aws_cloud/scripts/) | Parte III; requiere ECR, Secrets Manager, RDS y configuración del frontend. |

No ejecutar ambas plantillas como si fueran una sola arquitectura. Los scripts de AWS crean recursos con costo potencial y se deben revisar para la cuenta y región concretas. El despliegue real sigue pendiente de los datos de AWS del equipo.

## Para entender la historia sin perderte

1. Leer la [consigna](docs/Proyecto_Integrador_Quinto_Semestre.pdf) y este mapa.
2. Abrir la [guía de ejecución](docs/guias_ejecucion_e_infraestructura/00_INDICE_EJECUCION_Y_LECTURA.md) según la variante que necesites.
3. Examinar la [Parte I cloud](docs/arquitectura_cloud_parte1/) y los [entregables por materia](docs/documentacion_por_materia/README.md).
4. Consultar [cambios y pruebas](VERIFICACION_GIT_Y_CONSIGNAS_NUBE.md) para distinguir lo probado de lo propuesto.

Las guías antiguas pueden conservar comandos o afirmaciones de una fase anterior. Cuando haya contradicción, comprobar primero el código y la configuración actual y registrar la decisión en la bitácora.
