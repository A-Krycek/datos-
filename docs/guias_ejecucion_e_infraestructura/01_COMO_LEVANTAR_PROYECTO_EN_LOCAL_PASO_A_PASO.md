# SECCIÓN 1: CÓMO LEVANTAR EL PROYECTO EN LOCAL PASO A PASO

Esta guía explica desde cero cómo ejecutar **EcoRAEE Cloud** (Backend FastAPI + Base SQLite local + Frontend SPA Vanilla + Algoritmo Matemático + Pruebas Automatizadas) en tu propia computadora Windows, Linux o macOS.

---

## Parte 1.1 — Prerrequisitos del Equipo
* **Python 3.10 o superior** (verificado con Python 3.12).
* **Git** (opcional para control de versiones).
* Navegador web moderno (Chrome, Edge o Firefox).

---

## Parte 1.2 — Preparar Entorno Virtual y Variables de Entorno

Abre una terminal en la **raíz de la carpeta del proyecto** (`ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE/`):

### En Windows (PowerShell)
```powershell
python -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
```

### En Linux / macOS
```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
```

**¿Qué contiene `backend/.env` para desarrollo local?**
* `ENVIRONMENT=development` (activa modo local y permite crear usuarios de prueba).
* `DATABASE_URL=sqlite:///./ecoraee_dev.db` (usa SQLite nativo sin necesidad de instalar PostgreSQL).
* `CORS_ORIGINS=http://localhost:8000,http://127.0.0.1:8000`

---

## Parte 1.3 — Inicializar Base Local y Crear Usuarios de Prueba (`seed_dev.py`)

Por seguridad, el backend productivo no trae contraseñas quemadas. En entorno local debes generar los 5 roles de prueba ejecutando el script oficial de seed (desde la raíz del proyecto):

```bash
python -m backend.scripts.seed_dev --password "TuPasswordLocal2026"
```

Esto crea los siguientes usuarios con hash seguro **bcrypt**:
* `admin_sys` (`ROL_ADMIN`)
* `operador_carlos` (`ROL_OPERADOR`)
* `tecnico_maria` (`ROL_TECNICO`)
* `logistica_diego` (`ROL_LOGISTICA`)
* `auditor_ana` (`ROL_AUDITOR`)

*(Nota: Este script está bloqueado automáticamente si `ENVIRONMENT=production`).*

---

## Parte 1.4 — Levantar el Servidor Backend y el Frontend SPA

Desde la raíz del proyecto, inicia Uvicorn:

```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

Una vez activo, abre en tu navegador:
1. **Aplicación Web Frontend (SPA Vanilla UIDE):** [http://localhost:8000/app](http://localhost:8000/app)
2. **Documentación Interactiva API (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)
3. **Health Check del Sistema:** [http://localhost:8000/health](http://localhost:8000/health)

*(Opcional: Si deseas personalizar URLs de API o bucket para pruebas locales en el cliente, edita `frontend/vanilla/config.js` sin hardcodear secretos).*

---

## Parte 1.5 — Ejecutar el Algoritmo Matemático Independiente (Edmonds-Karp)

Para ejecutar y verificar únicamente el módulo de optimización de red logística (`math/edmonds_karp.py`):

```bash
python math/edmonds_karp.py
```

Calcula el flujo máximo sobre la red dirigida (**3,100.00 kg/sem** en escenario base y **2,000.00 kg/sem** en contingencia) y reporta las aristas saturadas del Corte Mínimo.

---

## Parte 1.6 — Ejecutar Pruebas Automatizadas y Linter de Calidad

Desde la raíz del proyecto (usando base SQLite temporal aislada, sin alterar tu base local):

```bash
# 1. Ejecutar suite de pruebas (CP-01 a CP-16 + pruebas negativas de seguridad)
python -m pytest backend/tests -q

# 2. Verificar estilo y calidad de código Python con Ruff
python -m ruff check backend
```
