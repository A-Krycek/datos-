# ADR-002: Gestión de Evidencias Digitales Fotográficas con Amazon S3

**Estado:** Aprobado  
**Fecha:** Noviembre 2026  
**Decisores:** Equipo EcoRAEE Cloud  

---

## 1. Contexto y Problema
El requerimiento funcional RF-CL-01 y las reglas de negocio de trazabilidad exigen que cada dispositivo recibido cuente con evidencia física fotográfica que certifique su estado real de ingreso, evitando fraudes y asegurando la cadena de custodia en el ecosistema de economía circular. Guardar imágenes binarias en la base de datos relacional degrada el rendimiento de disco y memoria.

## 2. Decisión
* Se desacopló el almacenamiento de objetos mediante **Amazon S3** (`ecoraee-evidencias-storage` / `ecoraee-evidencias-uide-2026`).
* Se estableció como **obligatoria** la captura fotográfica en el formulario de registro de dispositivos del frontend (`createDevicePhoto`).
* El backend proporciona el endpoint `/api/v1/evidences/upload/{qr}` para subir directamente los archivos binarios a S3 o convertirlos a un almacenamiento estructurado persistente en fallback local si AWS S3 no se encuentra disponible temporalmente.
* La URL inmutable y metadatos de la evidencia quedan vinculados a la bitácora de trazabilidad del dispositivo en la base de datos relacional.

## 3. Consecuencias
* Almacenamiento eficiente de bajo costo dentro de los 5 GB de la Capa Gratuita de AWS.
* Trazabilidad auditable mediante visor web y galería de evidencias (`.evidence-card`).
* Resiliencia ante fallos de conexión mediante contingencia local con `FileReader`.
