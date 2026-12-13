# 01. ARQUITECTURA EMPRESARIAL E INDUSTRIAL — DOCUMENTACIÓN DE DECISIONES, EJECUCIÓN Y DEFENSA

Para la defensa de las 16 semanas consulta [estudio por unidades](../arquitectura_empresarial/ESTUDIO_POR_UNIDADES.md), [glosario](../arquitectura_empresarial/GLOSARIO_DEFENSA_ECORAEE.md) y [riesgos e indicadores](../arquitectura_empresarial/GUIA_DEFENSA_ECORAEE.md). El diseño de las entregas iniciales describe EC2. La evolución técnica se encuentra en las plantillas de ECS Fargate.

**Asignatura:** Arquitectura Empresarial e Industrial (`05-SIN-A`)  
**Docente:** Ing. Iván Galo Reyes Chacón  
**Requisitos Asociados:** `RF-AE-01` a `RF-AE-06`  
**Artefactos en el Repositorio:**
* [`docs/arquitectura_empresarial/Fase 1 - Diagnostico y Arquitectura Empresarial AS-IS.pdf`](../arquitectura_empresarial/Fase%201%20-%20Diagnostico%20y%20Arquitectura%20Empresarial%20AS-IS.pdf)
* [`docs/arquitectura_empresarial/Grupo_Pazmino_Herrera_Llamuca_AEI02_EcoRAEE_TO-BE.docx`](../arquitectura_empresarial/Grupo_Pazmino_Herrera_Llamuca_AEI02_EcoRAEE_TO-BE.docx)
* [`docs/arquitectura_empresarial/diagramas_fuentes_y_renders/`](../arquitectura_empresarial/diagramas_fuentes_y_renders/) (`D1` a `D6` en `.bpmn`, `.mmd`, `.png`)
* [`docs/arquitectura_empresarial/Assignment_Phase_D_TOGAF.md`](../arquitectura_empresarial/Assignment_Phase_D_TOGAF.md)
* [`docs/adr/`](../adr/) (`ADR-001` a `ADR-005`)
* **Banco Completo de Preguntas del Sílabo (Semanas 1–16):** [`01B_BANCO_PREGUNTAS_ARQUITECTURA_SILABO_COMPLETO.md`](01B_BANCO_PREGUNTAS_ARQUITECTURA_SILABO_COMPLETO.md)

---

## 1. El POR QUÉ de Cada Decisión Arquitectónica

### 1.1 ¿Por qué utilizar TOGAF ADM como marco de referencia principal?
* **Decisión:** Adoptar **TOGAF (The Open Group Architecture Framework)** estructurado por fases (Visión A, Negocio B, Sistemas de Información C —Datos y Aplicaciones— y Tecnología D), complementado con **BPMN 2.0** para modelado de procesos.
* **Por qué:** TOGAF proporciona una metodología iterativa estándar internacional para alinear objetivos estratégicos de economía circular con capacidades tecnológicas medibles, evitando construir software aislado ("soluciones isla").
* **Alternativa descartada:** Usar únicamente diagramas informales de flujo o solo Zachman sin método de transición; Zachman clasifica artefactos, pero no ofrece un ciclo de transformación (*Gap Analysis* y *Roadmap*) de AS-IS a TO-BE como TOGAF ADM.

### 1.2 ¿Por qué separar estrictamente la Arquitectura AS-IS de la TO-BE?
* **Por qué:** En la Fase 1 (`AS-IS`), se demostró que el campus operaba con registros dispersos, hojas de cálculo aisladas, pérdida de custodia y cero visibilidad de capacidades (`P-01` a `P-06`). Sin diagnosticar formalmente el AS-IS, no es posible justificar la inversión en trazabilidad QR, almacenamiento S3 ni optimización matemática en la arquitectura objetivo (`TO-BE`).

### 1.3 ¿Por qué entregar los diagramas D1–D6 en triple formato (`.bpmn`, `.mmd`, `.png`)?
* **Por qué:** La restricción académica del syllabus (Sección 3.3) exige que los diagramas de arquitectura y flujo se entreguen en sintaxis **Mermaid editable** además de herramientas estándar como **BPMN 2.0 XML** (compatible con Camunda/Bizagi/Draw.io) y renders PNG de alta resolución para revisión inmediata sin depender de software propietario.

### 1.4 ¿Por qué implementar Architecture Decision Records (ADRs) y un Architecture Review Board (ARB)?
* **Por qué:** El syllabus (Sección 7.1 y 8.4) exige gobierno formal de arquitectura. Los **5 ADRs** (`ADR-001` a `ADR-005`) registran el contexto, decisión y consecuencias de cada cambio crítico (ej. eliminar SQLAlchemy, elegir S3 privado, migrar EC2 a PM2), simulando el control real de un comité ARB ante excepciones o riesgos técnicos.

---

## 2. El CÓMO se Ejecutó Todo (Paso a Paso Real)

1. **Línea Base AS-IS (Parcial 1):**
   * Se levantaron actores iniciales, mapa de capacidades actuales, procesos informales de recepción y matriz de problemas (`P-01` a `P-06`).
2. **Arquitectura Objetivo TO-BE (`AEI-02` - Parcial 2):**
   * **Vista `D1` (Mapa de Capacidades):** Se diseñaron **10 capacidades** organizadas en 2 niveles (`CAP-01` a `CAP-10`), cubriendo recepción, evaluación técnica, logística, trazabilidad e indicadores circulares.
   * **Vista `D2` (Proceso Principal BPMN 2.0):** Se construyó el diagrama BPMN XML (`D2_Proceso_Principal_TO-BE.bpmn`) con **5 carriles/participantes**, **14 actividades** y **3 compuertas exclusivas XOR** (decisión de clasificación: Reutilizable/Reparable vs. Reciclable vs. No Recuperable).
   * **Vista `D3` (Arquitectura de Información):** Se modelaron **10 Objetos de Información** (`OI-01` a `OI-10`) y sus propietarios de datos para eliminar duplicidad de hojas de cálculo.
   * **Vista `D4` (Arquitectura de Aplicaciones):** Se definió el Portal Web SPA y **8 módulos lógicos** (`MOD-01` a `MOD-08`) que luego se mapearon directamente a los routers de FastAPI (`auth.py`, `devices.py`, `evidences.py`, `network.py`).
   * **Vista `D5` (Arquitectura Tecnológica):** Se estructuraron **7 componentes tecnológicos** (`TEC-01` a `TEC-07`) sobre AWS (S3, EC2, RDS PostgreSQL, VPC, IAM, CloudWatch).
   * **Vista `D6` (Vista Integrada):** Trazabilidad transversal completa (`Actor -> Proceso -> Capacidad -> Información -> Aplicación -> Tecnología`) en 3 cadenas de extremo a extremo.
3. **Documentación Fase D (Infraestructura Tecnológica):**
   * Se formalizó el uso de catálogos esenciales (**Technology Standards Catalog** y **Technology Portfolio Catalog**) y matrices (**Application/Technology Matrix**) en [`Assignment_Phase_D_TOGAF.md`](../arquitectura_empresarial/Assignment_Phase_D_TOGAF.md).

---

## 3. Posibles Preguntas de los Profesores (Defensa) y Respuestas Clave

1. **¿Cuál es la diferencia fundamental entre la arquitectura AS-IS y su arquitectura TO-BE?**  
   * **Respuesta:** En el *AS-IS* la gestión dependía de registros desconectados en Excel/papel sin trazabilidad de estados ni análisis de capacidad logística. En el *TO-BE* introducimos un repositorio transaccional único en RDS, asignación de códigos QR inmutables, evidencias fotográficas en S3, separación de privilegios por rol y cálculo matemático de flujo máximo en red.

2. **¿Cómo garantizan que los diagramas TO-BE no se quedaron solo en papel y sí reflejan el software real?**  
   * **Respuesta:** Cada módulo lógico de la vista `D4` (`MOD-01` a `MOD-08`) tiene correspondencia directa en el código: la autenticación corresponde a `auth.py`, la trazabilidad y baja lógica a `devices.py`, evidencias a `evidences.py`, y optimización a `network.py`; igualmente los componentes `TEC` de la vista `D5` coinciden exactamente con la plantilla CloudFormation `02_PLANTILLA_IAC_CLOUDFORMATION_ECORAEE.yaml`.

3. **En TOGAF Fase D, ¿cuáles son los dos catálogos esenciales y para qué sirve cada uno en EcoRAEE?**  
   * **Respuesta:** Primero, el **Technology Standards Catalog**, que define qué tecnologías están aprobadas en el proyecto (ej. Python 3.10+, FastAPI, PostgreSQL 16, Ubuntu 24.04 LTS, PM2) para evitar dispersión tecnológica. Segundo, el **Technology Portfolio Catalog**, que inventaria los activos físicos o virtuales actualmente desplegados (la instancia EC2 `ip-172-31-12-142`, la BD RDS, los buckets S3).

4. **¿Qué representa la Application/Technology Matrix en su proyecto?**  
   * **Respuesta:** Es la matriz que mapea cada aplicación o módulo lógico sobre la plataforma tecnológica que la ejecuta; por ejemplo, mapea la *API REST FastAPI* sobre el runtime *Python 3.12 + Uvicorn + PM2* ejecutándose en *AWS EC2 Ubuntu*, y el *Frontend SPA Vanilla* sobre el servicio de hosting estático *Amazon S3*.

5. **En el diagrama BPMN `D2`, ¿por qué usaron compuertas XOR y qué regla de negocio controlan?**  
   * **Respuesta:** Las 3 compuertas XOR modelan decisiones mutuamente excluyentes del ciclo de vida: la principal bifurca el flujo tras la evaluación técnica del dispositivo hacia *Reacondicionamiento/Donación* (`REUTILIZABLE`/`REPARABLE`), *Reciclaje* (`RECICLABLE`) o *Disposición Segura* (`NO_RECUPERABLE`), haciendo cumplir visualmente la regla `RN-04` que prohíbe donar chatarra a beneficiarios.

6. **¿Cómo aplicaron el concepto de Gap Analysis (Análisis de Brechas) entre AS-IS y TO-BE?**  
   * **Respuesta:** Al contrastar los dominios AS-IS y TO-BE identificamos brechas concretas: falta de identidad única por dispositivo (resuelta con `codigo_qr`), ausencia de respaldo visual (resuelta con carga obligatoria a S3), riesgo de borrado de auditoría (resuelto con baja lógica `activo = 0`) y desconocimiento de cuellos de botella (resuelto con Edmonds-Karp).

7. **¿Qué función cumple el Architecture Review Board (ARB) y los ADRs en su repositorio?**  
   * **Respuesta:** El ARB actúa como órgano de gobierno que valida decisiones técnicas frente a restricciones de negocio y costo. Documentamos ese gobierno mediante los archivos `ADR-001` a `ADR-005` en `docs/adr/`, explicando por ejemplo por qué reemplazamos SQLAlchemy (`ADR-001`) o por qué usamos PM2 en lugar de `systemd` (`ADR-004`).

8. **¿Por qué incluyeron a un actor externo como el Gestor de Reciclaje dentro de la arquitectura de procesos si no es empleado de la universidad?**  
   * **Respuesta:** Porque el ecosistema es de economía circular y la trazabilidad exige cerrar el ciclo (`RN-08`). Sin confirmar la recepción y manifiesto del gestor externo o del beneficiario, el estado nunca puede pasar a `TRAZABILIDAD_CERRADA`.

9. **¿Cómo impactó el análisis de otra asignatura (por ejemplo Innovación o Matemática Discreta) en sus decisiones de Arquitectura Empresarial?**  
   * **Respuesta:** La restricción ética de privacidad de *Innovación en la Sociedad* (`RNF-10`) modificó nuestra arquitectura de información (`D3`), eliminando datos personales reales de donantes en los objetos de información y sustituyéndolos por identificadores sintéticos anónimos y certificados de borrado seguro.

10. **¿Qué es un Processing Diagram según TOGAF Fase D y cómo se refleja en EcoRAEE?**  
    * **Respuesta:** Es un diagrama enfocado en las unidades de código desplegables y cómo se instancian sobre la plataforma tecnológica. En EcoRAEE muestra cómo el paquete `backend/app` corre dentro de `uvicorn` administrado por `PM2` en el nodo EC2 comunicándose por red privada VPC (puerto 5432) hacia RDS y vía IAM Role hacia S3.
