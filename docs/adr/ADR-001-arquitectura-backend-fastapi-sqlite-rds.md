# ADR-001: Arquitectura Backend Híbrida con FastAPI, SQLite y PostgreSQL RDS

**Estado:** Aprobado  
**Fecha:** Octubre - Noviembre 2026  
**Decisores:** Equipo EcoRAEE Cloud (Daniel Pazmiño, Matias Herrera, Ihair Llamuca)  
**Contexto Académico:** UIDE / ASU — Quinto Semestre  

---

## 1. Contexto y Problema
El proyecto requiere una API REST transaccional que soporte el ciclo de vida de los RAEE, garantice integridad referencial, soporte auditoría inmutable y se integre con un algoritmo de flujo máximo en redes. La arquitectura debe operar tanto en entornos locales de desarrollo rápido como en la nube AWS (Amazon RDS PostgreSQL) dentro del límite de costo cero ($0.00 USD/mes - Free Tier).

## 2. Decisión
Se seleccionó **FastAPI (Python 3.10+)** como framework backend por su alto rendimiento asíncrono, documentación automática interactiva (OpenAPI / Swagger UI en `/docs`) y tipado estricto con Pydantic V2.  
Para la persistencia, se implementó una **capa dual desacoplada**:
* **SQLite nativo** (`sqlite3` estándar) para desarrollo local y ejecución instantánea de pruebas sin requerir servicios externos pesados.
* **PostgreSQL 16 en Amazon RDS** (`psycopg2`) para el despliegue en producción en la nube AWS.
* Se eliminaron capas intermedias rígidas de ORM como SQLAlchemy tradicional que generaban fricciones con `lastrowid` y secuencias complejas en motores mixtos.

## 3. Consecuencias
* **Positivas:**
  * Arranque inmediato en menos de 1 segundo.
  * Compatibilidad total con la suite de pruebas unitarias y de integración (`test_api_plan.py`).
  * Facilidad de migración y compatibilidad con el esquema relacional de 30 tablas.
* **Negativas / Mitigaciones:**
  * Las sentencias SQL deben manejar sintaxis compatible para inserción y retorno (`RETURNING` vs `lastrowid`), lo cual se resolvió en `database.py`.
