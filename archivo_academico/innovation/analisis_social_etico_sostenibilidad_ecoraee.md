# Análisis Social, Ético y de Sostenibilidad — EcoRAEE Cloud

**Asignatura:** Innovación en la Sociedad  
**Carrera:** Ingeniería en Sistemas de Información — Quinto Semestre  
**Institución:** Universidad Internacional del Ecuador (UIDE) / Arizona State University (ASU)  
**Equipo:** Daniel Pazmiño, Matias Herrera, Ihair Llamuca  

---

## 1. Identificación de Actores y Asimetrías de Poder (RF-IN-01)

El ecosistema de gestión de Residuos de Aparatos Eléctricos y Electrónicos (RAEE) en el Distrito Metropolitano de Quito involucra múltiples actores con intereses contrapuestos y asimetrías de poder significativas:

| Actor | Interés Principal | Nivel de Poder / Influencia | Grado de Visibilidad | Asimetría / Riesgo Identificado |
| :--- | :--- | :---: | :---: | :--- |
| **Generadores Institucionales (Empresas/Universidades)** | Baja de inventarios, cumplimiento tributario y RSC. | Alto | Visible | Priorizan certificados rápidos sin verificar el tratamiento ambiental real. |
| **Generadores Ciudadanos** | Deshacerse de chatarra electrónica acumulada en hogares. | Bajo | Parcialmente visible | Desconocimiento de puntos de entrega limpios y brecha de alfabetización digital. |
| **Recicladores de Base / Informales** | Sustento económico diario mediante venta de metales. | Muy Bajo | **Poco Visible (Marginado)** | Exposición a metales pesados (plomo, mercurio), explotación económica por intermediarios. |
| **Gestores Ambientales Autorizados** | Maximizar rentabilidad del procesamiento y cumplimiento normativo. | Medio-Alto | Visible | Monopolización de certificaciones y altos costos operativos. |
| **Técnicos de Reacondicionamiento** | Recuperar componentes funcionales para darles segunda vida. | Medio | Visible | Dependencia de repuestos y falta de esquemas estandarizados de prueba. |
| **Comunidades Beneficiarias (Escuelas Rurales)** | Acceso a tecnología funcional reacondicionada. | Bajo | **Poco Visible (Receptor)** | Riesgo de recibir "chatarra funcional" de corta vida útil sin soporte técnico. |

---

## 2. Comparación de Modelos de Innovación: Top-Down vs. Bottom-Up (RF-IN-02)

* **Enfoque Top-Down (Gubernamental / Corporativo):**  
  Regulaciones estrictas impuestas por el Ministerio del Ambiente o municipios con multas y sellos. Aunque genera marcos legales formales, frecuentemente ignora la realidad socioeconómica de los recolectores de base, criminalizando su labor y empujándolos a la clandestinidad.
* **Enfoque Bottom-Up (Comunitario / Economía Popular):**  
  Iniciativas barriales y gremiales de recolección selectiva. Tienen gran penetración comunitaria y flexibilidad, pero carecen de tecnología, trazabilidad inmutable y capacidad de escala.
* **Intervención Híbrida EcoRAEE Cloud:**  
  La plataforma implementa una articulación híbrida: proporciona herramientas de nivel corporativo (trazabilidad blockchain/QR, auditoría, algoritmo de flujo) pero habilita interfaces accesibles y esquemas de incentivos inclusivos que integran a los recicladores de base como operadores formalizados del inventario.

---

## 3. Evaluación Ética, Privacidad y Justicia Ambiental (RF-IN-03)

1. **Principio de Minimización de Datos (RNF-10):**  
   EcoRAEE Cloud no almacena datos personales sensibles de los ciudadanos. Se anonimizan los registros mediante identificadores sintéticos (`GEN-001`, `OP-002`) y solo se audita el flujo técnico y el peso de los componentes.
2. **Sanitización Inmutable de Datos (Data Wiping):**  
   Antes de autorizar la transferencia de cualquier equipo clasificado como "Reutilizable", el sistema exige una certificación obligatoria de borrado seguro bajo el estándar DoD 5220.22-M o NIST SP 800-88, protegiendo la privacidad del generador previo.
3. **Justicia Ambiental y Colonialismo de Residuos:**  
   Se previene el "dumping tecnológico" hacia comunidades vulnerables mediante la regla de negocio **RN-04**: ningún equipo catalogado como "No Recuperable" puede ser donado a entidades educativas beneficiarias.

---

## 4. Plan de Intervención Innovadora e Indicadores (RF-IN-04)

### Medidas Concretas Incorporadas en el MVP:
* **Módulo de Donación Transparente:** Asignación verificada de equipos reacondicionados a escuelas periféricas con métricas de ciclo de vida remanente (> 2 años de vida útil estimada).
* **Trazabilidad de Evidencia Fotográfica en AWS S3:** Garantiza que cada dispositivo no sea desviado a vertederos clandestinos.

### Indicadores de Impacto Social y Ambiental:
$$\text{Tasa de Recuperación Circular (TRC)} = \frac{\text{Kg Reacondicionados} + \text{Kg Reciclados Valiosos}}{\text{Kg Totales Recibidos}} \times 100$$
$$\text{Brecha Digital Reducida (BDR)} = \text{Número de Estudiantes Beneficiados con Hardware Reacondicionado}$$
$$\text{CO}_2\text{e Evitado} = \text{Kg de Equipos Reutilizados} \times 1.85 \text{ kg CO}_2\text{e/kg eq.}$$

---

## 5. Escenario Futuro Crítico (2030) (RF-IN-05)

Hacia el año 2030, la proliferación de residuos de inteligencia artificial (aceleradores neuronales, racks de cómputo desechados y sensores IoT) saturará los vertederos tradicionales si no existen redes descentralizadas de logística inversa. EcoRAEE Cloud se proyecta como una plataforma interoperable conectada con smart cities y gemelos digitales municipales, permitiendo una asignación en tiempo real del flujo de RAEE mediante contratos inteligentes y algoritmos de optimización de corte mínimo.
