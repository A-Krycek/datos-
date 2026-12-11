# EcoRAEE Cloud — Plataforma de Gestión y Trazabilidad de Residuos Electrónicos

Para trabajar en VS Code, abre [EcoRAEE-App.code-workspace](EcoRAEE-App.code-workspace). La [guía inicial](00_EMPIEZA_AQUI_ECORAEE.md) explica cómo preparar Python o Docker. Con el entorno listo, selecciona **Terminal → Ejecutar tarea** y elige la aplicación local (puerto 8000) o los cuatro microservicios (puerto 8080). En ambos casos la interfaz se abre en la ruta `/app/`.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![AWS Cloud](https://img.shields.io/badge/AWS-EC2%20%7C%20RDS%20%7C%20S3-FF9900.svg)](https://aws.amazon.com/)
[![PM2 Process Manager](https://img.shields.io/badge/PM2-Daemon%20Active-2B037A.svg)](https://pm2.keymetrics.io/)
[![Tests Pass](https://img.shields.io/badge/Tests-16%2F16%20Pass%20(100%25)-brightgreen.svg)]()
[![UIDE Official Branding](https://img.shields.io/badge/UIDE-Vino%20Tinto%20%26%20Oro-920049.svg)](https://www.uide.edu.ec/)

Plataforma Cloud para la gestión, trazabilidad inmutable y optimización matemática de residuos de aparatos eléctricos y electrónicos (RAEE) en un ecosistema de economía circular para el Distrito Metropolitano de Quito, Ecuador.

---

## 👥 Equipo de Trabajo e Institución
* **Universidad:** Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)
* **Carrera:** Ingeniería en Sistemas de Información
* **Nivel:** Quinto Semestre — Período Académico 2026
* **Integrantes del Equipo:**
  * Daniel Pazmiño
  * Matias Herrera
  * Ihair Llamuca
* **Docente Titular / Tutora:** Ing. María del Carmen Salazar Torres
* **Docente Arquitectura Empresarial:** Ing. Iván Galo Reyes Chacón

---

## 🏛️ Articulación Curricular de las 5 Asignaturas

| Asignatura | Aporte Principal al Proyecto EcoRAEE | Entregables y Ubicación |
| :--- | :--- | :--- |
| **Arquitectura Empresarial** | Modelo AS-IS, TO-BE, vistas TOGAF, BPMN de procesos y hoja de ruta. | [`docs/arquitectura_empresarial/`](docs/arquitectura_empresarial/) |
| **Sistemas de Gestión de Bases de Datos** | Modelo EER, 30 tablas, DDL/DML, transacciones ACID y soporte dual PostgreSQL RDS / SQLite. | [`database/`](database/) |
| **Estructuras Matemáticas Discretas** | Formalización lógica de reglas y algoritmo Edmonds-Karp para flujo máximo en la red. | [`math/`](math/) |
| **Arquitectura en la Nube (AWS)** | Arquitectura de costo cero ($0/mes), VPC, EC2 Ubuntu, S3 evidencias y PM2. | [`infrastructure/`](infrastructure/) |
| **Innovación en la Sociedad** | Análisis ético, inclusión de recicladores de base, sanitización de datos y pitch en inglés. | [`innovation/`](innovation/) |

---

## 📁 Estructura del Repositorio (Estándar Internacional)

```text
├── .github/workflows/ci.yml       # Integración continua automatizada (CI)
├── docs/                          # Memoria técnica, AS-IS/TO-BE, AEI-03 Roadmap, Parte III AWS, ADRs y guías por materia
├── frontend/                      # SPA Vanilla con identidad UIDE, evidencias S3 y soporte Híbrido
├── backend/                       # API REST FastAPI modular (monolito endurecido) y suite pytest
├── microservices/                 # Parte III: 4 microservicios Docker (Auth, Devices, Evidences, Network) + Gateway Nginx
├── serverless/                    # Parte III: 3 AWS Lambdas + SAM template + SQS/DLQ + SNS + DynamoDB
├── database/                      # Scripts SQL Server, PostgreSQL RDS y diagramas EER
├── math/                          # Algoritmo de flujo Edmonds-Karp y datasets JSON
├── infrastructure/                # CloudFormation (Base + ECS/ECR/Fargate), scripts deploy/teardown y Nginx HTTPS
├── innovation/                    # Evaluación ética, social y pitch en inglés
├── evidence/                      # Reportes de pruebas automatizadas y logs de producción
├── docker-compose.yml             # Orquestación local de microservicios + PostgreSQL + Gateway (:8080)
├── CAMBIOS_PARTE_3_AWS.md         # Registro técnico de la evolución a Microservicios + Serverless (PR #4)
├── ECORAEE_COMPENDIO_TOTAL_PARA_PRUEBA_GITHUB_IO.md # Compendio maestro para pruebas interactivas
├── DOCUMENTACION_GENERAL_ECORAEE_MASTER.md # Memoria técnica integral del proyecto
├── HISTORIAL_CAMBIOS_Y_ERRORES.md # Bitácora cronológica de cambios y errores resueltos
├── BITACORA_CONTEXTO_Y_DECISIONES.md # Registro vivo continuo de decisiones y cambios con fecha
├── README.md                      # Presentación general del proyecto
└── CONTRIBUTING.md                # Directrices de desarrollo y pruebas
```

---

## 🚀 Inicio Rápido (Desarrollo Local)

### 1. Backend API (FastAPI)
```bash
python -m venv venv
# Activar entorno (Windows: .\venv\Scripts\activate | Linux: source venv/bin/activate)
python -m pip install -r backend/requirements.txt
# Configurar primero SECRET_KEY (aleatoria, mínimo 32 caracteres) en el entorno o .env de la raíz.
fastapi run backend/app/main.py --host 127.0.0.1 --port 8000
```
* **Swagger UI / Documentación:** [http://localhost:8000/docs](http://localhost:8000/docs)
* **Frontend SPA montado:** [http://localhost:8000/app](http://localhost:8000/app)

### 2. Ejecución de Pruebas Automatizadas
```bash
python -m pytest -q
```
Ejecutar desde la raíz del repositorio. Incluye backend, microservicios y funciones serverless.

---

## 📖 Documentación Completa, Ejecución Seccionada y Defensa por Asignatura
* **Orden y Arquitectura Parte III AWS (Microservicios + Serverless):** [`docs/memoria_tecnica/ORDEN_PARTE_III_MICROSERVICIOS_SERVERLESS_AWS.md`](docs/memoria_tecnica/ORDEN_PARTE_III_MICROSERVICIOS_SERVERLESS_AWS.md) · [`docs/arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md`](docs/arquitectura_cloud_parte3/01_ARQUITECTURA_FINAL_HIBRIDA_AWS.md) · [`CAMBIOS_PARTE_3_AWS.md`](CAMBIOS_PARTE_3_AWS.md)
* **Avance AEI-03 Semana 16 (Roadmap y Gobierno ARB):** [`docs/arquitectura_empresarial/AEI-03_Semana16_EcoRAEE/`](docs/arquitectura_empresarial/AEI-03_Semana16_EcoRAEE/)
* **Guías de Ejecución Seccionadas (Local, AWS, SQL Server y Parte III):** [`docs/guias_ejecucion_e_infraestructura/00_INDICE_EJECUCION_Y_LECTURA.md`](docs/guias_ejecucion_e_infraestructura/00_INDICE_EJECUCION_Y_LECTURA.md)
* **Responsabilidades por Integrante (Grupo 8):** [`docs/equipo_y_contexto/RESPONSABILIDADES_POR_INTEGRANTE_GRUPO_8.md`](docs/equipo_y_contexto/RESPONSABILIDADES_POR_INTEGRANTE_GRUPO_8.md)
* **Bitácora Viva de Contexto y Decisiones:** [`BITACORA_CONTEXTO_Y_DECISIONES.md`](BITACORA_CONTEXTO_Y_DECISIONES.md)
* **Memoria Técnica Maestra:** [`DOCUMENTACION_GENERAL_ECORAEE_MASTER.md`](DOCUMENTACION_GENERAL_ECORAEE_MASTER.md)
* **Historial de Cambios y Errores Resueltos:** [`HISTORIAL_CAMBIOS_Y_ERRORES.md`](HISTORIAL_CAMBIOS_Y_ERRORES.md)
* **Guías Dedicadas por Materia (Decisiones, Ejecución y Preguntas de Profesores):** [`docs/documentacion_por_materia/`](docs/documentacion_por_materia/README.md)
