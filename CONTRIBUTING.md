# Guía de Contribución — Proyecto EcoRAEE Cloud

Esta guía define las pautas de trabajo colaborativo para el equipo de desarrollo del Proyecto Integrador.

## Ramas y Control de Versiones
1. La rama `main` contiene código estable, probado y listo para producción.
2. Todo cambio debe verificarse localmente antes de fusionarse.
3. Se recomienda mantener mensajes de confirmación semánticos (`feat:`, `fix:`, `docs:`, `test:`).

## Ejecución de Pruebas Obligatoria
Antes de enviar cambios a GitHub:
```bash
python -m ruff check backend
python -m pytest backend/tests -q
```
Las 16 pruebas automatizadas deben pasar al 100%.
