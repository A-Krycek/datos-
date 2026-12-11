# MEMORIA TÉCNICA Y DOCUMENTACIÓN GENERAL MASTER — PROYECTO ECORAEE CLOUD

**Institución:** Universidad Internacional del Ecuador (UIDE) en alianza con Arizona State University (ASU)  
**Carrera:** Ingeniería en Sistemas de Información  
**Semestre / Período:** Quinto Semestre — Período Académico 2026  
**Escenario Académico Oficial:** EcoRAEE Cloud — Plataforma Cloud para la Gestión, Trazabilidad y Optimización de Residuos Electrónicos en un Ecosistema de Economía Circular  
**Equipo de Desarrollo e Integración:**
* Daniel Pazmiño
* Matias Herrera
* Ihair Llamuca

**Docente Tutora:** Ing. María del Carmen Salazar Torres  
**Docente Arquitectura Empresarial:** Ing. Iván Galo Reyes Chacón  

---

## 1. Contexto, Problema y Articulación Curricular

### 1.1 El Problema Integrador
El Distrito Metropolitano de Quito enfrenta una creciente generación de Residuos de Aparatos Eléctricos y Electrónicos (RAEE). Históricamente, la gestión de estos residuos ha operado de forma fragmentada: generadores institucionales y ciudadanos sin puntos de acopio claros, recicladores informales marginados y expuestos a metales pesados, ausencia de trazabilidad física y digital, y saturación de capacidades en talleres y centros de reciclaje.

### 1.2 La Solución: EcoRAEE Cloud
EcoRAEE Cloud es un Producto Mínimo Viable (MVP) empresarial y modular que articula las 5 disciplinas fundamentales de la carrera:

```mermaid
flowchart TD
    subgraph AE["Arquitectura Empresarial (TOGAF / BPMN)"]
        AE1["Definición AS-IS y TO-BE"]
        AE2["Vistas de Negocio, Datos, Apps y Tecnología"]
    end

    subgraph MD["Estructuras Matemáticas Discretas"]
        MD1["Formalización Lógica de Reglas"]
        MD2["Algoritmo Edmonds-Karp G=(V,E)"]
    end

    subgraph BD["Sistemas de Gestión de Bases de Datos"]
        BD1["Modelo EER y 30 Tablas Normalizadas"]
        BD2["Transacciones ACID, Triggers y Consultas"]
    end

    subgraph CL["Arquitectura en la Nube (AWS)"]
        CL1["VPC, IAM, EC2 Ubuntu, RDS PostgreSQL"]
        CL2["Amazon S3 Evidencias y Automatización PM2"]
    end

    subgraph IS["Innovación en la Sociedad"]
        IS1["Inclusión de Recicladores de Base"]
        IS2["Ética, Sanitización de Datos y Pitch en Inglés"]
    end

    AE --> MD
    AE --> BD
    AE --> CL
    MD --> BD
    BD --> CL
    CL --> IS
```

---

## 2. Bitácora Exhaustiva de Correcciones Técnicas y Evolución

A lo largo del ciclo de vida del proyecto, se diagnosticaron y resolvieron los siguientes retos de ingeniería de software:

### Corrección 1: Saneamiento del Árbol Git por Corrupción de Nombres en Windows (NTFS `\r`)
* **Problema:** En confirmaciones previas de Git, varios archivos quedaron registrados con retornos de carro invisibles (`\r`) al final del nombre (e.g., `Header.jsx\r`, `styles.css\r`), lo que provocaba que Windows NTFS bloqueara operaciones de `git checkout`, `git pull` o `git read-tree` arrojando `error: invalid path`.
* **Solución Técnica:** Se ejecutó una limpieza de bajo nivel mediante `git -c core.protectNTFS=false update-index --force-remove` sobre los archivos con sufijo `\r`, reconstruyendo el hash del árbol Git en un commit limpio (`2a1622b`), garantizando la clonación sin fallos en cualquier sistema operativo.

### Corrección 2: Desacoplamiento de ORM y Soporte Nativo Dual (SQLite y PostgreSQL RDS)
* **Problema:** El uso de capas pesadas de ORM tradicionales presentaba conflictos con el manejo de secuencias y valores autoincrementales (`lastrowid` de SQLite frente al `RETURNING id` de PostgreSQL en Amazon RDS).
* **Solución Técnica:** Se modularizó `backend/app/database.py` para operar directamente con drivers nativos (`sqlite3` y `psycopg2`). El sistema detecta el motor activo de manera transparente y aplica migraciones dinámicas automáticas (tales como la incorporación del campo `activo` para baja lógica).

### Corrección 3: Enriquecimiento RESTful de la API y Verificación con 16 Casos de Prueba
* **Problema:** Los endpoints iniciales carecían de estándares formales REST: no resolvían dispositivos por ID numérico primario, no ofrecían paginación estructurada con metadatos, no emitían cabeceras estándar `Location` en creación (201) y realizaban bajas físicas destructivas de datos.
* **Solución Técnica:**
  * Se implementó resolución dual: `GET /devices/id/{id}` (por PK) y `GET /devices/{identifier}` (por código QR o ID).
  * Se implementó paginación completa con metadatos: `GET /devices?paginated=true&limit=10&offset=0` retornando `{total, limit, offset, items}`.
  * Respuestas semánticas: `POST /devices` retorna `201 Created` con la cabecera `Location: /api/v1/devices/{new_id}`.
  * Se añadió `PATCH /devices/{identifier}` para actualizaciones parciales autorizadas.
  * Se transformó el borrado físico en **Baja Lógica Inmutable**: `DELETE /devices/{identifier}` establece `activo = 0`, genera un evento histórico en la bitácora con estado 8 (`RETIRADO_BAJA`) y responde con `204 No Content`.
  * Se construyó la suite automatizada `test_api_plan.py` con 16 casos de prueba (CP-01 a CP-16), logrando un **100% de tasa de aprobación**.

### Corrección 4: Desbloqueo de Scroll Fluido y Aplicación de Identidad Institucional UIDE
* **Problema:** Las interfaces del frontend bloqueaban el desplazamiento vertical de la ventana debido a estilos restrictivos (`overflow: hidden; max-height: 100vh;`), impidiendo acceder a tablas extensas y paneles inferiores en resoluciones estándar.
* **Solución Técnica:** En `frontend/vanilla/styles.css` se restauró el flujo natural de scroll (`body { overflow-y: auto; scroll-behavior: smooth; min-height: 100vh; }`), se fijó la barra lateral como `sticky` a 65px y se implementó la paleta institucional oficial UIDE:
  * **Vino Tinto Principal:** `#920049`
  * **Oro Institucional:** `#E8A701`
  * **Vino Oscuro Profundo:** `#240012`
  * **Superficies y Fondos:** `#F8FAFC`

### Corrección 5: Evidencia Fotográfica Obligatoria en S3 y Galería Visual
* **Problema:** El registro de equipos corría el riesgo de ingresar información ficticia sin respaldo del estado físico del hardware.
* **Solución Técnica:** Se configuró como obligatorio el adjunto fotográfico en el formulario (`createDevicePhoto`). El frontend procesa la imagen y la envía al backend (`/api/v1/evidences/upload/{qr}`), el cual la almacena en **Amazon S3** (`ecoraee-evidencias-storage`). En el visor de trazabilidad se desplegó una galería visual con tarjetas dinámicas (`.evidence-card`, `.evidence-grid`, `.evidence-s3-badge`).

### Corrección 6: Detección y Mitigación de Bloqueo por Contenido Mixto (Mixed Content)
* **Problema:** Cuando el frontend se publica en un bucket S3 con SSL (`https://`), los navegadores web modernos bloquean por seguridad las peticiones hacia la API en EC2 servida en HTTP plano (`http://32.200.238.44:8000`).
* **Solución Técnica:** En `app.js` se programó en la función `checkHealth()` un monitor que detecta si el protocolo de origen es HTTPS y la API es HTTP. De ser así, despliega una notificación interactiva con un botón de redirección inmediata al endpoint HTTP oficial de S3 Website (`http://ecoraee-frontend-uide.s3-website.us-east-2.amazonaws.com`).

### Corrección 7: Despliegue en AWS EC2 y Gestión de Procesos con PM2
* **Problema:** En el servidor de producción EC2 (`ip-172-31-12-142`), Uvicorn corría como un proceso en segundo plano dependiente de terminal; ante reinicios de instancia o excepciones el servicio se detenía.
* **Solución Técnica:** Se migró la administración hacia **PM2**, configurando el proceso `ecoraee` apuntando al entorno virtual (`./venv/bin/uvicorn --name "ecoraee" -- app.main:app --host 0.0.0.0 --port 8000`). Se habilitó la persistencia mediante `pm2 save` y `pm2 startup`, permitiendo monitoreo en tiempo real (`pm2 status`, `pm2 logs`) y reinicios en caliente tras cada `git pull origin main`.

---

## 3. Estructura del Repositorio según Estándares Internacionales

Siguiendo las directrices del **Apéndice B y Sección 8.2 del Proyecto Integrador**, el proyecto se organiza en 8 directorios canónicos:

```text
ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE/
├── .github/workflows/ci.yml       # Integración continua automatizada (CI)
├── docs/                          # Memoria técnica, AS-IS/TO-BE, AEI-03 Roadmap, Parte III, TOGAF y ADRs
│   ├── arquitectura_empresarial/  # Entregables AEI-01, AEI-02 (TO-BE) y AEI-03 (Semana 16 Roadmap/ARB)
│   ├── arquitectura_cloud_parte3/ # Arquitectura Híbrida Parte III (Lucidchart, despliegue y guion video)
│   ├── documentacion_por_materia/ # Guías dedicadas por asignatura con preguntas de defensa
│   ├── equipo_y_contexto/         # Matriz de responsabilidades reales por integrante
│   ├── guias_ejecucion_e_infraestructura/ # Instructivos seccionados (Local, AWS y SQL Server)
│   ├── memoria_tecnica/           # Plan de trabajo, orden Parte III, matriz datos, feedback docente
│   └── adr/                       # Registros de decisiones arquitectónicas (ADR 001 - 005)
├── frontend/                      # Aplicación cliente web SPA Vanilla (con integración híbrida)
│   └── vanilla/                   # HTML5, CSS3 institucional UIDE, JS ES6+, config.js, assets
├── backend/                       # API REST FastAPI modular y transaccional (monolito endurecido)
│   ├── app/                       # Configuración, base de datos, seguridad, routers, esquemas
│   ├── scripts/                   # seed_dev.py para usuarios locales de desarrollo
│   └── tests/                     # Suite de pruebas automatizadas pytest (test_api_plan.py)
├── microservices/                 # Parte III: 4 microservicios Docker (auth, devices, evidences, network) + gateway
├── serverless/                    # Parte III: 3 AWS Lambdas + SAM template.yaml + SQS/DLQ + SNS + DynamoDB
├── database/                      # Modelado de datos y persistencia
│   ├── sql_server/                # Scripts DDL, DML, vistas, triggers y transacciones (Fases 2 y 3)
│   └── diagramas_eer/             # Modelos EER conceptuales, lógicos y físicos aprobados
├── math/                          # Formalización matemática y optimización de redes
│   ├── datasets/                  # Dataset de la red logística de Quito en JSON
│   └── edmonds_karp.py            # Algoritmo de flujo máximo y corte mínimo
├── infrastructure/                # Infraestructura como Código y Cloud AWS
│   ├── aws_cloud/                 # Blueprint, CloudFormation (Base + ECS/Fargate), scripts deploy/teardown, PM2, Nginx
│   ├── ci/                        # Pipeline completo ecoraee_ci.yml (backend + microservices + serverless)
│   └── downtime_resilience/       # Guía práctica y simulador interactivo de downtime
├── innovation/                    # Innovación social, ética y sostenibilidad
│   ├── analisis_social_etico_sostenibilidad_ecoraee.md # Actores, asimetrías y riesgos
│   └── executive_pitch_en.md      # Pitch ejecutivo de 5 minutos en idioma inglés
├── evidence/                      # Evidencias auditables organizadas por entrega
│   ├── test_results/              # Log de pruebas automatizadas aprobadas
│   └── deployment_logs/           # Logs y estado de PM2 en AWS EC2
├── docker-compose.yml             # Orquestación local de microservicios + PostgreSQL + Gateway
├── CAMBIOS_PARTE_3_AWS.md         # Registro de implementación Parte III (PR #4)
├── ECORAEE_COMPENDIO_TOTAL_PARA_PRUEBA_GITHUB_IO.md # Compendio para pruebas interactivas
├── DOCUMENTACION_GENERAL_ECORAEE_MASTER.md # Esta memoria técnica integral
├── HISTORIAL_CAMBIOS_Y_ERRORES.md          # Bitácora cronológica de cambios y fallos resueltos
├── BITACORA_CONTEXTO_Y_DECISIONES.md       # Registro vivo de contexto, decisiones y fechas
├── README.md                               # Portada y presentación del repositorio
└── CONTRIBUTING.md                         # Normas de contribución y trabajo en equipo
```

---

## 4. Matriz de Casos de Prueba Oficiales (CP-01 a CP-16)

| ID | Caso de Prueba Oficial | Condición de Entrada / Endpoint | Resultado Esperado | Resultado Obtenido | Estado |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **CP-01** | Acceso por Rol (Seguridad) | `POST /api/v1/auth/login` con credenciales válidas | Emisión de token JWT con rol del usuario | Token emitido y perfil validado en `/me` | **PASS (200)** |
| **CP-02** | Registro de Dispositivo y Lote | `POST /api/v1/devices` con payload de equipo nuevo | Inserción en inventario y cabecera `Location` | ID generado, cabecera `Location` devuelta | **PASS (201)** |
| **CP-03** | Control de Duplicidad QR | `POST /api/v1/devices` con código QR ya existente | Rechazo por conflicto de clave única | Error 409 Conflict controlado | **PASS (409)** |
| **CP-04** | Consulta por ID Primario (PK) | `GET /api/v1/devices/id/{id}` | Recuperación precisa del equipo por ID numérico | Dispositivo retornado con todos sus atributos | **PASS (200)** |
| **CP-05** | Consulta por ID Inexistente | `GET /api/v1/devices/id/999999` | Manejo de excepción de recurso no encontrado | Error 404 Not Found estandarizado | **PASS (404)** |
| **CP-06** | Consulta por Código QR | `GET /api/v1/devices/{qr}` | Recuperación precisa del equipo por su etiqueta QR | Datos completos del equipo recuperados | **PASS (200)** |
| **CP-07** | Trazabilidad Inmutable | `GET /api/v1/devices/{qr}/traceability` | Listado cronológico de estados y responsables | Bitácora de eventos secuenciales verificada | **PASS (200)** |
| **CP-08** | Paginación de Inventario | `GET /api/v1/devices?paginated=true&limit=2` | Metadatos `{total, limit, offset, items}` | Estructura paginada válida devuelta | **PASS (200)** |
| **CP-09** | Retrocompatibilidad Listado | `GET /api/v1/devices` (sin parámetro) | Lista plana de dispositivos compatible con frontend | Arreglo JSON directo retornado | **PASS (200)** |
| **CP-10** | Actualización Parcial PATCH | `PATCH /api/v1/devices/{id}` con `{peso_kg, obs}` | Modificación exclusiva de los campos enviados | Atributos actualizados exitosamente | **PASS (200)** |
| **CP-11** | Validación PATCH Vacío | `PATCH /api/v1/devices/{id}` con `{}` | Rechazo semántico por falta de datos | Error 422 Unprocessable Content emitido | **PASS (422)** |
| **CP-12** | Baja Lógica (Soft Delete) | `DELETE /api/v1/devices/{qr}` | Eliminación lógica sin pérdida de registros | Estado `activo=0`, código 204 No Content | **PASS (204)** |
| **CP-13** | Integridad Histórica en Baja | Verificación en base de datos del registro dado de baja | Registro preservado con evento en bitácora (estado 8) | Dispositivo preservado en base con trazabilidad | **PASS (OK)** |
| **CP-14** | Optimización de Flujo en Red | `GET /api/v1/network/optimize-flow` | Ejecución de Edmonds-Karp sobre aristas activas | Flujo Máximo de 3,100 kg/semana calculado | **PASS (200)** |
| **CP-15** | Salud del Sistema | `GET /health` | Estado del backend y comprobación de base de datos | `{status: "healthy", database: "connected"}` | **PASS (200)** |
| **CP-16** | Trazabilidad Extremo a Extremo | Ciclo completo: Registro $\to$ Foto $\to$ Clasificación $\to$ Flujo | Cierre auditable con evidencias fotográficas | Ciclo circular completado satisfactoriamente | **PASS (OK)** |

---

## 5. Instrucciones de Ejecución y Puesta en Marcha

### 5.1 Ejecución Local del Backend
```bash
# 1. Navegar al directorio backend
cd backend

# 2. Crear y activar entorno virtual
python -m venv venv
# En Windows:
.\venv\Scripts\activate
# En Linux/macOS:
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Iniciar servidor FastAPI
uvicorn app.main:app --reload --port 8000

# 5. Ejecutar suite de pruebas automatizadas
python -m pytest backend/tests -q
```
* **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
* **Frontend Montado:** [http://localhost:8000/app](http://localhost:8000/app)

### 5.2 Despliegue en Producción (AWS EC2 & PM2)
```bash
# Conectarse a la instancia EC2
ssh -i tu-llave.pem ubuntu@<HOST_PRODUCCION>

# Navegar y actualizar repositorio
cd ~/datos-
git pull origin main

# Reiniciar el servicio backend en PM2
pm2 restart ecoraee

# Verificar logs y salud
pm2 status
pm2 logs ecoraee
```

## 6. Estado técnico vigente después del endurecimiento

- La autenticación productiva usa bcrypt y no contiene credenciales demo ni bypass local.
- El seed de desarrollo se ejecuta explícitamente con `python -m backend.scripts.seed_dev --password "..."`.
- La API se valida con `python -m pytest backend/tests -q` y `python -m ruff check backend`.
- Las evidencias se registran en la tabla MVP `evidencia`, se validan hasta 5 MB y se almacenan con claves UUID en S3.
- El frontend obtiene la API y el bucket desde `frontend/vanilla/config.js`; no contiene IP ni nombre de bucket productivo.
- El puerto 8000 queda interno para Uvicorn/PM2. El acceso público debe pasar por HTTPS y el reverse proxy de `infrastructure/aws_cloud/04_CONFIGURACION_REVERSE_PROXY_NGINX_HTTPS.conf`.
- Las referencias a IPs, rutas antiguas y artefactos eliminados en las secciones históricas se conservan solo como contexto de errores previos.
