# 05. INNOVACIÓN EN LA SOCIEDAD — DOCUMENTACIÓN DE DECISIONES, EJECUCIÓN Y DEFENSA

**Asignatura:** Innovación en la Sociedad  
**Requisitos Asociados:** `RF-IN-01` a `RF-IN-05`, `RNF-07`, `RNF-10`, `CP-15`, `Criterio Global 10`  
**Artefactos en el Repositorio:**
* [`innovation/analisis_social_etico_sostenibilidad_ecoraee.md`](../../innovation/analisis_social_etico_sostenibilidad_ecoraee.md)
* [`innovation/executive_pitch_en.md`](../../innovation/executive_pitch_en.md)
* [`frontend/vanilla/index.html`](../../frontend/vanilla/index.html) y [`frontend/vanilla/styles.css`](../../frontend/vanilla/styles.css) (controles de accesibilidad e identidad)

---

## 1. El POR QUÉ de Cada Decisión Socio-Técnica

### 1.1 ¿Por qué combinar el modelo Top-Down con Bottom-Up en EcoRAEE Cloud?
* **Decisión:** Diseñar una plataforma de articulación **híbrida** que une estándares formales de auditoría y trazabilidad (*Top-Down*) con accesibilidad comunitaria para recicladores de base y generadores ciudadanos (*Bottom-Up*).
* **Por qué (`RF-IN-02`):** Una regulación exclusivamente *Top-Down* (multas, trámites rígidos) excluye a los recicladores informales que recolectan la mayor fracción real de basura electrónica en Quito, empujándolos a quemar cables al aire libre. Un modelo puramente *Bottom-Up* carece de trazabilidad legal. La plataforma híbrida digitaliza la custodia sin excluir al actor comunitario.

### 1.2 ¿Por qué el análisis ético modificó directamente el código y las reglas de negocio del software (Criterio de Aceptación #10)?
* **Decisión:** El análisis social/ético **produjo 3 cambios concretos** exigidos en la arquitectura técnica del producto:
  1. **Minimización de Datos y Privacidad (`RNF-10`):** Eliminación total de cédulas, correos personales o teléfonos reales de ciudadanos en la base de datos y API; uso exclusivo de identificadores sintéticos anonimizados (`GEN-001`, `OP-002`) y exigencia de borrado seguro (NIST SP 800-88) antes de reasignar equipos.
  2. **Bloqueo de "Dumping Tecnológico" (`RN-04`):** Implementación forzosa en SQL y backend impidiendo que equipos `NO_RECUPERABLE` sean donados a escuelas rurales como "caridad" (protegiendo la justicia ambiental de comunidades vulnerables).
  3. **Accesibilidad Digital (`RNF-07` / `CP-15`):** Incorporación de modo de alto contraste, tipografía ampliable (`large-font`), etiquetas claras sin jerga innecesaria y alertas comprensibles en el frontend SPA Vanilla.

### 1.3 ¿Por qué exigir fotografía obligatoria en S3 durante el registro de cada dispositivo?
* **Por qué:** Para combatir la corrupción, el desvío clandestino de chatarra valiosa y el abandono en quebradas. La evidencia fotográfica vinculada al QR genera transparencia auditable para todos los actores de la cadena de valor.

---

## 2. El CÓMO se Ejecutó Todo (Paso a Paso Real)

1. **Mapeo de Actores, Poder y Exclusión (`RF-IN-01`):**
   * Se documentó la matriz completa diferenciando **actores visibles** (Generadores institucionales, Gestores autorizados, Técnicos) y **actores poco visibles / marginados** (**Recicladores de base informales** y **Comunidades beneficiarias rurales**), analizando el riesgo de exposición a metales pesados (plomo, mercurio, cadmio) y asimetrías económicas.
2. **Definición de Indicadores Cuantitativos de Impacto (`RF-IN-04`):**
   * **Tasa de Recuperación Circular (TRC):** Porcentaje de kilogramos reacondicionados y reciclados respecto al total recibido.
   * **Brecha Digital Reducida (BDR):** Estudiantes beneficiados con hardware certificado ($\ge 2$ años de vida útil remanente).
   * **Emisiones Evitadas ($\text{CO}_2\text{e}$):** $\text{Kg Reutilizados} \times 1.85\text{ kg CO}_2\text{e/kg}$.
3. **Escenario Futuro Crítico 2030 y Pitch Ejecutivo en Inglés (`RF-IN-05`):**
   * Proyección hacia 2030 contemplando obsolescencia de aceleradores de IA, racks y dispositivos IoT urbanos.
   * Elaboración del guion estructurado cronometrado de 5 minutos en inglés en [`executive_pitch_en.md`](../../innovation/executive_pitch_en.md), cubriendo problema global ($>53$ millones de toneladas/año, $<3\%$ trazado formalmente en Ecuador), solución MVP, rigor de ingeniería, ética y visión.

---

## 3. Posibles Preguntas de los Profesores (Defensa) y Respuestas Clave

1. **Según el Criterio de Aceptación #10 del syllabus, ¿qué cambio concreto produjo su análisis ético y social en el diseño técnico del software?**  
   * **Respuesta:** Produjo tres modificaciones directas en el sistema: 1) En **Bases de Datos y API**, aplicamos minimización de datos (`RNF-10`) eliminando información personal real de ciudadanos donantes tras las observaciones; 2) En **Lógica de Negocio (`RN-04`)**, prohibimos por código y trigger asignar equipos `NO_RECUPERABLE` a beneficiarios sociales para evitar *dumping* de basura tóxica a escuelas; y 3) En **Frontend (`CP-15`)**, integramos controles de accesibilidad visual (tamaño de fuente y alto contraste) y mensajes claros de diagnóstico.

2. **¿Quiénes son los actores "poco visibles" en su mapa de actores y qué asimetría de poder sufren?**  
   * **Respuesta:** Los **recicladores de base informales** (quienes asumen el riesgo sanitario de manipular metales pesados con ingresos mínimos frente a intermediarios y grandes gestores autorizados) y las **escuelas rurales beneficiarias** (con bajo poder de negociación, expuestas a recibir equipos obsoletos inservibles sin garantía si no existe trazabilidad).

3. **¿Cómo evitan que EcoRAEE Cloud genere "exclusión digital" para operarios o recicladores con baja alfabetización tecnológica?**  
   * **Respuesta:** Mediante una interfaz web progresiva muy limpia (`frontend/vanilla/`), navegación simple en barra lateral fija, autocompletado con `<datalist>` en categorías/modelos para evitar errores de tipeo, botones con alto contraste UIDE y lectura ágil mediante códigos QR en lugar de formularios complejos de códigos internos.

4. **¿Qué riesgo de privacidad existe al donar una computadora usada y cómo lo resuelve su arquitectura?**  
   * **Respuesta:** Un equipo donado puede contener datos personales sensibles o credenciales corporativas en su disco duro. Por ello, dentro del flujo de evaluación técnica y orden de trabajo (`ORDEN_TRABAJO` / `TRATAMIENTO`), se exige registrar la certificación de borrado seguro (sanitización NIST SP 800-88) antes de autorizar el cambio de estado hacia `LISTO_DONACION`.

5. **¿Cómo diferencian una innovación puramente comercial de una "innovación responsable" en este proyecto?**  
   * **Respuesta:** Una app comercial buscaría solo maximizar el margen por tonelada de cobre/oro recuperado enviando todo a trituración industrial. EcoRAEE prioriza la **jerarquía circular**: primero evalúa si es reutilizable o reparable para reducir la brecha digital educativa (`BDR`), y solo envía a reciclaje o celda segura lo que técnicamente no es viable recuperar, transparentando todo con evidencia en S3.

6. **¿Qué es la "justicia ambiental" en el contexto de los RAEE?**  
   * **Respuesta:** Garantizar que las cargas tóxicas del consumo tecnológico (plomo, mercurio, cadmio de monitores y baterías) no sean trasladadas ni abandonadas en barrios periféricos o comunidades rurales vulnerables sin capacidad de tratamiento seguro.

7. *(En Inglés - Pitch Check)* **Could you summarize the social and technical value proposition of EcoRAEE Cloud in 60 seconds?**  
   * **Respuesta modelo:** *"Every year, less than 3% of electronic waste in Ecuador is formally traced, creating severe toxic pollution while rural schools lack basic computers. EcoRAEE Cloud solves both problems with an end-to-end circular economy platform built on AWS Free Tier. Every device gets a unique QR code and mandatory S3 photo evidence upon arrival. Our FastAPI backend enforces immutable custody rules and uses the Edmonds-Karp maximum flow algorithm to eliminate logistical bottlenecks across Quito. Crucially, we apply responsible innovation by enforcing strict data wiping, preventing toxic waste dumping on vulnerable communities, and integrating informal recyclers into a transparent, dignified workflow."*

8. *(En Inglés)* **What does your "Privacy by Design" approach guarantee?**  
   * **Respuesta modelo:** *"It guarantees data minimization: we never store real citizen personal data in our cloud database, using anonymized synthetic IDs instead, and we require certified data sanitization under NIST standards before any refurbished device can be donated to a school."*

9. **¿Cómo miden cuantitativamente si la intervención innovadora tuvo éxito?**  
   * **Respuesta:** A través de tres métricas implementadas en el análisis y reportes del dashboard: la **Tasa de Recuperación Circular (TRC)**, el número de equipos efectivamente asignados a beneficiarios (**BDR**) frente al volumen reciclado, y los kilogramos de $\text{CO}_2$ equivalente evitados calculados por peso recuperado.

10. **¿Qué pasaría en su escenario futuro hacia 2030 si no se adopta un sistema como EcoRAEE?**  
    * **Respuesta:** Con la aceleración de recambio de hardware de IA, sensores IoT y baterías de litio, los botaderos locales colapsarán bajo toxicidad electrónica acumulativa mientras se agrava la desigualdad de acceso educativo. Un ecosistema digitalizado permite anticipar cuellos de botella de capacidad antes de que ocurran emergencias sanitarias.
