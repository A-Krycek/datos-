# EcoRAEE Cloud — Plataforma de Gestión y Trazabilidad de Residuos Electrónicos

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
├── docs/                          # Memoria técnica, AS-IS/TO-BE, TOGAF, ADRs y guías por materia
├── frontend/                      # SPA Vanilla con identidad UIDE y evidencias S3
├── backend/                       # API REST FastAPI modular y suite de pruebas
├── database/                      # Scripts SQL Server, PostgreSQL RDS y diagramas EER
├── math/                          # Algoritmo de flujo Edmonds-Karp y datasets JSON
├── infrastructure/                # Plantillas CloudFormation, blueprint AWS y reportes EC2
├── innovation/                    # Evaluación ética, social y pitch en inglés
├── evidence/                      # Reportes de pruebas automatizadas y logs de producción
├── DOCUMENTACION_GENERAL_ECORAEE_MASTER.md # Memoria técnica integral del proyecto
├── HISTORIAL_CAMBIOS_Y_ERRORES.md # Bitácora cronológica de cambios y errores resueltos
├── README.md                      # Presentación general del proyecto
└── CONTRIBUTING.md                # Directrices de desarrollo y pruebas
```

---

## 🚀 Inicio Rápido (Desarrollo Local)

### 1. Backend API (FastAPI)
```bash
cd backend
python -m venv venv
# Activar entorno (Windows: .\venv\Scripts\activate | Linux: source venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
* **Swagger UI / Documentación:** [http://localhost:8000/docs](http://localhost:8000/docs)
* **Frontend SPA montado:** [http://localhost:8000/app](http://localhost:8000/app)

### 2. Ejecución de Pruebas Automatizadas
```bash
cd backend
python -m pytest backend/tests -q
```
*(Verifica los 16 casos de prueba del plan de mejora API REST con 100% de éxito).*

---

## 📖 Documentación Completa y Defensa por Asignatura
* **Memoria Técnica Maestra:** [`DOCUMENTACION_GENERAL_ECORAEE_MASTER.md`](DOCUMENTACION_GENERAL_ECORAEE_MASTER.md)
* **Historial de Cambios y Errores Resueltos:** [`HISTORIAL_CAMBIOS_Y_ERRORES.md`](HISTORIAL_CAMBIOS_Y_ERRORES.md)
* **Guías Dedicadas por Materia (Decisiones, Ejecución y Preguntas de Profesores):** [`docs/documentacion_por_materia/`](docs/documentacion_por_materia/README.md)
