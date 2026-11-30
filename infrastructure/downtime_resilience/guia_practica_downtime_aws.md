# 📘 Guía Maestra de Downtime Anual en Arquitecturas AWS

Esta guía está diseñada con un único objetivo central: **aprender a calcular con total precisión cuánto tiempo al año pasará caído un servicio o arquitectura completa de AWS**. Sin rodeos innecesarios, enfocada en la matemática práctica, los Acuerdos de Nivel de Servicio (SLA) oficiales y la resolución sistemática de 30 arquitecturas.

---

## 1. La Matemática Fundamental del Downtime

Para calcular el tiempo de inactividad (*downtime*) anual, utilizamos la constante canónica de minutos en un año estándar de 365 días:

$$\text{Minutos al año} = 365\text{ días} \times 24\text{ horas/día} \times 60\text{ minutos/hora} = 525,600\text{ minutos}$$

### Fórmulas Esenciales

* **Downtime Anual (en minutos):**
  $$\text{Downtime}_{\text{anual}} = (1 - A_{\text{total}}) \times 525,600\text{ min}$$

* **Downtime Anual (en horas):**
  $$\text{Downtime}_{\text{horas}} = \frac{\text{Downtime}_{\text{min}}}{60} = (1 - A_{\text{total}}) \times 8,760\text{ h}$$

* **Downtime Mensual (base 30 días = 43,200 min / base 365/12 = 43,800 min):**
  $$\text{Downtime}_{\text{mensual}} \approx \frac{\text{Downtime}_{\text{anual}}}{12}$$

---

### 💡 Ejemplo Directo: ¿Cuánto tiempo al año se caerá una EC2 con 99.99%?

Si dispones de una instancia o arquitectura con SLA de **99.99%**:
1. **Convertir el porcentaje a decimal:**
   $$A = \frac{99.99}{100} = 0.9999$$
2. **Calcular la tasa de indisponibilidad:**
   $$1 - A = 1 - 0.9999 = 0.0001\quad (0.01\%)$$
3. **Multiplicar por los minutos anuales:**
   $$\text{Downtime} = 0.0001 \times 525,600\text{ min} = \mathbf{52.56\text{ minutos al año}}$$
4. **En horas y formato exacto:**
   $$\frac{52.56}{60} = \mathbf{0.876\text{ horas}} \approx \mathbf{52\text{ minutos y } 33.6\text{ segundos al año}}.$$

---

## 2. Tabla Canónica de SLAs de AWS

Valores oficiales de SLA de disponibilidad utilizados en certificaciones de AWS y diseño de arquitecturas en producción:

| Servicio AWS | Tipo / Configuración | SLA Oficial (%) | Factor Decimal ($A$) | Downtime Anual (Min) | Downtime Anual (Horas) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Amazon Route 53** | DNS Global 100% SLA | **100.0%** | `1.00000` | **0.00 min** | 0.00 h |
| **Amazon DynamoDB** | Global Tables (Multi-Región) | **99.999%** | `0.99999` | **5.26 min** | 0.088 h (5 min 15 s) |
| **Application Load Balancer (ALB)** | Balanceador Capa 7 Multi-AZ | **99.99%** | `0.9999` | **52.56 min** | 0.876 h (52 min 34 s) |
| **Amazon EC2** | Multi-AZ (2+ instancias distribuidas) | **99.99%** | `0.9999` | **52.56 min** | 0.876 h |
| **Amazon DynamoDB** | Región Única (Single Region) | **99.99%** | `0.9999` | **52.56 min** | 0.876 h |
| **Amazon Aurora** | Clúster MySQL/PostgreSQL Multi-AZ | **99.99%** | `0.9999` | **52.56 min** | 0.876 h |
| **Amazon ElastiCache** | Redis con Multi-AZ Failover | **99.99%** | `0.9999` | **52.56 min** | 0.876 h |
| **AWS Lambda** | Cómputo Serverless | **99.95%** | `0.9995` | **262.80 min** | 4.380 h (4 h 22 min 48 s) |
| **Amazon API Gateway** | REST / HTTP APIs | **99.95%** | `0.9995` | **262.80 min** | 4.380 h |
| **Amazon RDS** | Despliegue Multi-AZ (Standby réplica) | **99.95%** | `0.9995` | **262.80 min** | 4.380 h |
| **Amazon S3** | Standard Storage | **99.9%** | `0.999` | **1,051.20 min** | 17.520 h (17 h 31 min 12 s) |
| **Amazon CloudFront** | Red de Distribución (CDN) | **99.9%** | `0.999` | **1,051.20 min** | 17.520 h |
| **Amazon SQS / SNS** | Mensajería Standard | **99.9%** | `0.999` | **1,051.20 min** | 17.520 h |
| **Amazon Cognito** | User Pools / Identidad | **99.9%** | `0.999` | **1,051.20 min** | 17.520 h |
| **Amazon EC2** | Instancia Individual (Single Instance) | **99.5%** | `0.995` | **2,628.00 min** | 43.800 h (1 d 19 h 48 min) |
| **Amazon RDS** | Single-AZ (Sin réplica automática) | **99.5%** | `0.995` | **2,628.00 min** | 43.800 h |

---

## 3. Los Tres Patrones de Composición Arquitectónica

```mermaid
flowchart TD
    subgraph Serie["1. Patrón en Serie (Multiplicativo)"]
        S1["Comp A (0.999)"] --> S2["Comp B (0.999)"] --> S3["Comp C (0.995)"]
        classDef serieStyle fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#fff;
        class S1,S2,S3 serieStyle;
    end
    
    subgraph Paralelo["2. Patrón en Paralelo (Redundante)"]
        P_IN["Entrada"] --> P1["Nodo A (0.995)"]
        P_IN --> P2["Nodo B (0.995)"]
        P1 --> P_OUT["Salida"]
        P2 --> P_OUT
        classDef parStyle fill:#1e293b,stroke:#4ade80,stroke-width:2px,color:#fff;
        class P1,P2 parStyle;
    end
```

### Regla 1: Componentes en Serie (Cadena Crítica)
* **Principio:** Si cualquiera de los componentes falla, toda la arquitectura queda inaccesible.
* **Fórmula:**
  $$A_{\text{total}} = A_1 \times A_2 \times \dots \times A_n$$
* **Comportamiento:** La disponibilidad total **siempre es menor** que la del componente con el menor SLA. Cada nuevo componente en serie añade riesgo y aumenta el downtime.

### Regla 2: Componentes en Paralelo (Alta Disponibilidad / Redundancia)
* **Principio:** El sistema sigue operativo si al menos uno de los componentes redundantes continúa funcionando.
* **Fórmula General:**
  $$A_{\text{total}} = 1 - \big((1 - A_1) \times (1 - A_2) \times \dots \times (1 - A_n)\big)$$
* **Fórmula para $n$ componentes idénticos:**
  $$A_{\text{total}} = 1 - (1 - A)^n$$
* **Comportamiento:** La disponibilidad total **siempre es superior** a la de cualquiera de los componentes individuales. El downtime se reduce de manera exponencial.

### Regla 3: Arquitecturas Híbridas (Mixtas)
* **Procedimiento:**
  1. Identificar y resolver primero cada bloque en paralelo para convertirlo en un único componente equivalente: $A_{\text{paralelo}} = 1 - (1 - A)^n$.
  2. Multiplicar todos los componentes restantes en serie:
     $$A_{\text{total}} = A_{\text{serie\_1}} \times A_{\text{paralelo\_eq}} \times A_{\text{serie\_2}}$$

---

## 3.1. El Método de "Una Sola Línea Directa" para la Calculadora

Este es el método más rápido y elegante cuando no quieres perder tiempo haciendo 4 pasos separados ni sufrir por errores de redondeo. 

### ¿De dónde sale el famoso `0.0001` de la fórmula?
Muchos se confunden al ver números como `0.0001` o `0.005`. La explicación es la **tasa de falla (indisponibilidad)**:
* Si un servicio tiene disponibilidad $A = 99.99\% = 0.9999$, su probabilidad de fallar es:
  $$\text{Falla} = 1 - 0.9999 = \mathbf{0.0001}$$
* Si tienes **2 instancias EC2 idénticas en paralelo (redundancia)**, para que el sistema caiga, **ambas deben fallar a la vez**. La probabilidad de que ambas fallen al mismo tiempo es:
  $$\text{Fallo simultáneo} = 0.0001 \times 0.0001 = (0.0001)^2$$
* Por lo tanto, la disponibilidad del bloque redundante es:
  $$A_{\text{EC2\_redundante}} = \big(1 - (0.0001 \times 0.0001)\big)$$
* Como este bloque está en serie con la base de datos RDS ($0.9999$), se multiplican:
  $$\text{Disponibilidad Total} = \underbrace{\big(1 - (0.0001 \times 0.0001)\big)}_{\text{Las 2 EC2 en redundancia}} \times \underbrace{0.9999}_{\text{El RDS}}$$

### Ecuación Maestra Directa para calcular el Downtime en 1 solo paso:
Si quieres meter directamente en Google, en una calculadora Casio o en tu celular la fórmula para que te devuelva los **minutos caídos al año de golpe**:

$$\text{Downtime (min)} = \Big(1 - \Big[\big(1 - (0.0001 \times 0.0001)\big) \times 0.9999\Big]\Big) \times 525,600$$

### La "Plantilla Universal de 1 Línea" para cualquier arquitectura:
Para cualquier ejercicio, solo sigue esta estructura:

$$\text{Downtime} = \Big(1 - \big[\text{Comp\_Serie}_1 \times \big(1 - (\text{falla}_A \times \text{falla}_B)\big) \times \text{Comp\_Serie}_2\big]\Big) \times 525,600$$

* Donde $\text{falla} = (1 - \text{SLA\_decimal})$.
  * Si el SLA es $99.5\% \implies \text{falla} = 1 - 0.995 = \mathbf{0.005}$.
  * Si el SLA es $99.9\% \implies \text{falla} = 1 - 0.999 = \mathbf{0.001}$.
  * Si el SLA es $99.95\% \implies \text{falla} = 1 - 0.9995 = \mathbf{0.0005}$.
  * Si el SLA es $99.99\% \implies \text{falla} = 1 - 0.9999 = \mathbf{0.0001}$.

---

## 3.2. Caso de Estudio Canónico: EC2 + RDS (Single-AZ vs Multi-AZ)

Este es el cálculo más consultado en la industria y en certificaciones de AWS. La aplicación web depende obligatoriamente de Cómputo (EC2) y Base de Datos (RDS) en serie.

### Escenario A: Configuración Básica (Single-AZ / Instancias Aisladas)
* **SLA EC2 Single Instance:** 99.5% ($0.995$)
* **SLA RDS Single-AZ:** 99.5% ($0.995$)
* **Disponibilidad Compuesta:**
  $$A_{\text{total}} = 0.995 \times 0.995 = \mathbf{0.990025}\quad (\mathbf{99.0025\%})$$
* **Indisponibilidad:**
  $$1 - 0.990025 = \mathbf{0.009975}\quad (0.9975\%)$$
* **Cálculo en Minutos ($525,600$ min/año):**
  $$\text{Downtime} = 0.009975 \times 525,600 = \mathbf{5,242.86\text{ minutos al año}}$$
* **Cálculo en Horas ($8,760$ h/año):**
  $$\text{Downtime} = 0.009975 \times 8,760 = \mathbf{87.381\text{ horas al año}}$$
* **Desglose Exacto:** **3 días, 15 horas, 22 minutos y 52 segundos fuera de línea.**
* **Ecuación Directa para Calculadora:**
  $$(1 - (0.995 \times 0.995)) \times 525600 \implies \mathbf{5,242.86\text{ min}}$$

---

### Escenario B: Configuración de Alta Disponibilidad (Multi-AZ)
* **SLA EC2 Multi-AZ:** 99.99% ($0.9999$)
* **SLA RDS Multi-AZ:** 99.95% ($0.9995$)
* **Disponibilidad Compuesta:**
  $$A_{\text{total}} = 0.9999 \times 0.9995 = \mathbf{0.99940005}\quad (\mathbf{99.940005\%})$$
* **Indisponibilidad:**
  $$1 - 0.99940005 = \mathbf{0.00059995}\quad (0.059995\%)$$
* **Cálculo en Minutos ($525,600$ min/año):**
  $$\text{Downtime} = 0.00059995 \times 525,600 = \mathbf{315.33\text{ minutos al año}}$$
* **Cálculo en Horas ($8,760$ h/año):**
  $$\text{Downtime} = 0.00059995 \times 8,760 = \mathbf{5.2556\text{ horas al año}}$$
* **Desglose Exacto:** **5 horas, 15 minutos y 20 segundos fuera de línea.**
* **Ecuación Directa para Calculadora:**
  $$(1 - (0.9999 \times 0.9995)) \times 525600 \implies \mathbf{315.33\text{ min}}$$

### Comparación de Impacto:
| Arquitectura | Disponibilidad | Downtime al Año | Reducción de Downtime |
| :--- | :---: | :---: | :---: |
| **Básica (Single-AZ)** | `99.00%` | **87.38 horas** (3 d 15 h 22 m) | *Línea Base* |
| **Alta Disponibilidad (Multi-AZ)** | `99.94%` | **5.26 horas** (5 h 15 m 20 s) | **¡94% menos tiempo caído!** |

> [!WARNING]
> **Cuidado con el redondeo prematuro:**
> Al resolver ejercicios, no trunques a 3 o 4 decimales en pasos intermedios. Por ejemplo, utilizar $0.99487$ en lugar de $0.9948756$ puede desplazar el downtime anual en varios minutos (2,696.3 min vs 2,693.4 min). En esta guía mostramos tanto el valor exacto como el redondeado comúnmente aceptado.

---

## 4. Los 30 Ejercicios Resueltos Paso a Paso

---

### Ejercicio 1: Arquitectura Serverless Básica (Serie)
Una petición pasa obligatoriamente por **Amazon API Gateway**, **AWS Lambda** y **Amazon DynamoDB (Región única)**.

```mermaid
flowchart LR
    API["API Gateway<br>(99.95%)"] --> LAM["AWS Lambda<br>(99.95%)"] --> DDB["DynamoDB Única<br>(99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{API}} \times A_{\text{Lambda}} \times A_{\text{DynamoDB}}$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9995 \times 0.9995 \times 0.9999 = 0.99890025\quad (\mathbf{99.89\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99890025) \times 525,600 = 0.00109975 \times 525,600 = \mathbf{578.03\text{ min}}\quad (\approx \mathbf{578.1\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{9.63\text{ horas}}$ (9 h 38 min 1.7 s).

---

### Ejercicio 2: Alta Disponibilidad Pura (Paralelo)
Dos instancias **Amazon EC2 (Single Instance)** operan bajo redundancia activa.

```mermaid
flowchart LR
    IN((Tráfico)) --> EC2A["EC2 Single A (99.5%)"]
    IN --> EC2B["EC2 Single B (99.5%)"]
    EC2A --> OUT((Salida))
    EC2B --> OUT
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - \big((1 - A_1) \times (1 - A_2)\big) = 1 - (1 - 0.995)^2$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 1 - (0.005)^2 = 1 - 0.000025 = \mathbf{0.999975}\quad (\mathbf{99.9975\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.000025 \times 525,600 = \mathbf{13.14\text{ min}}\quad (\approx \mathbf{13.1\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{0.219\text{ horas}}$ (13 min 8.4 s). *(De 43.8 horas caído que tendría una sola EC2, pasa a solo 13 minutos al duplicar la instancia).*

---

### Ejercicio 3: Arquitectura Híbrida con Cuello de Botella
Un **Application Load Balancer (ALB)** distribuye a **2 instancias EC2 (Single)** en paralelo, conectadas a un **Amazon RDS (Single-AZ)**.

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> EC2A["EC2 Single 1 (99.5%)"]
    ALB --> EC2B["EC2 Single 2 (99.5%)"]
    EC2A --> RDS["RDS Single-AZ (99.5%)"]
    EC2B --> RDS
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{ALB}} \times \big[1 - (1 - A_{\text{EC2}})^2\big] \times A_{\text{RDS\_Single}}$$
* **Procedimiento numérico:**
  1. Capa EC2 en paralelo: $1 - (0.005)^2 = 0.999975$.
  2. Cadena en serie: $A_{\text{total}} = 0.9999 \times 0.999975 \times 0.995 = \mathbf{0.9948756}\quad (\mathbf{99.488\%})$.
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9948756) \times 525,600 = \mathbf{2,693.37\text{ min}}$$
  *(Si se trunca a $0.99487$: $(1 - 0.99487) \times 525,600 = \mathbf{2,696.3\text{ min}}$).*
* **Equivalencia en Horas:** $\mathbf{44.89\text{ horas}}$ (1 día, 20 h 53 min). El RDS Single-AZ actúa como un severo cuello de botella que degrada todo el sistema.

---

### Ejercicio 4: Distribución de Contenido Estático Global (Serie)
Sitio web en serie con **Amazon Route 53**, **Amazon CloudFront** y **Amazon S3 (Standard)**.

```mermaid
flowchart LR
    R53["Route 53 (100%)"] --> CF["CloudFront (99.9%)"] --> S3["S3 Standard (99.9%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{Route53}} \times A_{\text{CloudFront}} \times A_{\text{S3}}$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 1.0 \times 0.999 \times 0.999 = \mathbf{0.998001}\quad (\mathbf{99.8001\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.998001) \times 525,600 = 0.001999 \times 525,600 = \mathbf{1,050.67\text{ min}}\quad (\approx \mathbf{1,050.6\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{17.51\text{ horas}}$ (17 h 30 min 40 s).

---

### Ejercicio 5: Arquitectura Web Monolítica Básica (Serie)
Cadena monolítica usando **ALB**, una **instancia EC2 (Single)** y **Amazon RDS (Single-AZ)**.

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> EC2["EC2 Single (99.5%)"] --> RDS["RDS Single (99.5%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{ALB}} \times A_{\text{EC2\_Single}} \times A_{\text{RDS\_Single}}$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9999 \times 0.995 \times 0.995 = \mathbf{0.989926}\quad (\mathbf{98.99\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.989926) \times 525,600 = 0.010074 \times 525,600 = \mathbf{5,294.90\text{ min}}\quad (\approx \mathbf{5,295.4\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{88.25\text{ horas}}$ (3 días, 16 h 14 min).

---

### Ejercicio 6: Evolución a Multi-AZ (Serie)
Mejora de la arquitectura monolítica: **ALB**, **EC2 (Multi-AZ)** y **RDS (Multi-AZ)** todos en serie.

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> EC2["EC2 Multi-AZ (99.99%)"] --> RDS["RDS Multi-AZ (99.95%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{ALB}} \times A_{\text{EC2\_Multi}} \times A_{\text{RDS\_Multi}}$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9999 \times 0.9999 \times 0.9995 = \mathbf{0.9993001}\quad (\mathbf{99.93\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9993001) \times 525,600 = \mathbf{367.86\text{ min}}\quad (\approx \mathbf{367.9\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{6.13\text{ horas}}$ (6 h 7 min 51 s). *(El paso a Multi-AZ reduce el downtime de 88 horas a solo 6 horas).*

---

### Ejercicio 7: Serverless Global de Alta Resiliencia (Serie)
Flujo en serie: **Route 53**, **API Gateway**, **AWS Lambda** y **DynamoDB (Global Tables)**.

```mermaid
flowchart LR
    R53["Route 53 (100%)"] --> API["API Gateway (99.95%)"] --> LAM["Lambda (99.95%)"] --> DDB["DynamoDB Global (99.999%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 1.0 \times 0.9995 \times 0.9995 \times 0.99999$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 1.0 \times 0.99900025 \times 0.99999 = \mathbf{0.99899026}\quad (\mathbf{99.899\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99899026) \times 525,600 = \mathbf{530.72\text{ min}}\quad (\approx \mathbf{530.8\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{8.85\text{ horas}}$ (8 h 50 min 43 s).

---

### Ejercicio 8: Redundancia Extrema de Cómputo (Paralelo Triple)
Tres instancias **EC2 (Single)** operando activamente en paralelo.

```mermaid
flowchart LR
    IN((Tráfico)) --> E1["EC2 1 (99.5%)"]
    IN --> E2["EC2 2 (99.5%)"]
    IN --> E3["EC2 3 (99.5%)"]
    E1 --> OUT((OK))
    E2 --> OUT
    E3 --> OUT
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - (1 - A)^3 = 1 - (0.005)^3$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 1 - 0.000000125 = \mathbf{0.999999875}\quad (\mathbf{99.9999\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.000000125 \times 525,600 = \mathbf{0.0657\text{ min}}\quad (\approx \mathbf{3.94\text{ segundos al año}})$$

---

### Ejercicio 9: Redundancia de Bases de Datos (Paralelo)
Dos instancias **RDS (Single-AZ)** operando como clúster activo-activo.

```mermaid
flowchart LR
    IN((DB Write/Read)) --> R1["RDS Single 1 (99.5%)"]
    IN --> R2["RDS Single 2 (99.5%)"]
    R1 --> OUT((OK))
    R2 --> OUT
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - (1 - 0.995)^2 = 1 - (0.005)^2 = \mathbf{0.999975}\quad (\mathbf{99.9975\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.000025 \times 525,600 = \mathbf{13.14\text{ min}}\quad (\approx \mathbf{13.1\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{0.219\text{ horas}}$ (13 min 8 s).

---

### Ejercicio 10: Backend Complejo (Híbrido)
**ALB** en serie con un grupo de **3 instancias EC2 (Single)** en paralelo, conectado a un **RDS (Multi-AZ)**.

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> P1["EC2 1 (99.5%)"]
    ALB --> P2["EC2 2 (99.5%)"]
    ALB --> P3["EC2 3 (99.5%)"]
    P1 --> RDS["RDS Multi-AZ (99.95%)"]
    P2 --> RDS
    P3 --> RDS
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{ALB}} \times \big[1 - (0.005)^3\big] \times A_{\text{RDS\_Multi}}$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9999 \times 0.999999875 \times 0.9995 = \mathbf{0.9993999}\quad (\mathbf{99.94\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9993999) \times 525,600 = \mathbf{315.40\text{ min}}\quad (\approx \mathbf{315.8\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{5.26\text{ horas}}$ (5 h 15 min 24 s).

---

### Ejercicio 11: Almacenamiento Redundante (Paralelo)
Dos buckets de **Amazon S3 (Standard)** independientes operando en paralelo con replicación.

```mermaid
flowchart LR
    IN((Petición)) --> B1["S3 Bucket 1 (99.9%)"]
    IN --> B2["S3 Bucket 2 (99.9%)"]
    B1 --> OUT((Data))
    B2 --> OUT
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - (1 - 0.999)^2 = 1 - (0.001)^2 = 1 - 0.000001 = \mathbf{0.999999}\quad (\mathbf{99.9999\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.000001 \times 525,600 = \mathbf{0.5256\text{ min}}\quad (\approx \mathbf{31.5\text{ segundos al año}})$$

---

### Ejercicio 12: Microservicios en Cadena (Serie)
Petición en serie a través de: **API Gateway**, luego **Lambda 1**, **Lambda 2**, **Lambda 3** y finalmente **DynamoDB (Región única)**.

```mermaid
flowchart LR
    API["API Gateway<br>(99.95%)"] --> L1["Lambda 1<br>(99.95%)"] --> L2["Lambda 2<br>(99.95%)"] --> L3["Lambda 3<br>(99.95%)"] --> DDB["DynamoDB<br>(99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = (A_{\text{Lambda}})^4 \times A_{\text{DynamoDB}} = (0.9995)^4 \times 0.9999$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9980015 \times 0.9999 = \mathbf{0.9979017}\quad (\mathbf{99.79\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9979017) \times 525,600 = \mathbf{1,102.87\text{ min}}\quad (\approx \mathbf{1,103.7\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{18.38\text{ horas}}$ (18 h 22 min 52 s).

---

### Ejercicio 13: Clúster Multi-AZ de Máxima Resiliencia (Paralelo)
Dos instancias **EC2 (Multi-AZ)** operando en paralelo con redundancia activa.

```mermaid
flowchart LR
    IN((Tráfico)) --> E1["EC2 Multi-AZ A (99.99%)"]
    IN --> E2["EC2 Multi-AZ B (99.99%)"]
    E1 --> OUT((OK))
    E2 --> OUT
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - (1 - 0.9999)^2 = 1 - (0.0001)^2 = 1 - 0.00000001 = \mathbf{0.99999999}\quad (\mathbf{8\text{ nueves}})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.00000001 \times 525,600 = \mathbf{0.005256\text{ min}}\quad (\approx \mathbf{0.315\text{ segundos al año}})$$

---

### Ejercicio 14: Frontend Estático y Backend Serverless (Serie)
Cadena en serie estricta: **CloudFront**, **S3 (Standard)**, **API Gateway** y **AWS Lambda**.

```mermaid
flowchart LR
    CF["CloudFront<br>(99.9%)"] --> S3["S3 Standard<br>(99.9%)"] --> API["API Gateway<br>(99.95%)"] --> LAM["Lambda<br>(99.95%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = (0.999)^2 \times (0.9995)^2$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.998001 \times 0.99900025 = \mathbf{0.997003}\quad (\mathbf{99.70\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.997003) \times 525,600 = \mathbf{1,575.09\text{ min}}\quad (\approx \mathbf{1,576.8\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{26.25\text{ horas}}$ (1 día, 2 h 15 min 5 s).

---

### Ejercicio 15: Híbrida Avanzada Multi-AZ
**Route 53** apunta a un **ALB**, que balancea a **2 instancias EC2 (Multi-AZ)** en paralelo, conectadas a un **RDS (Multi-AZ)**.

```mermaid
flowchart LR
    R53["Route 53 (100%)"] --> ALB["ALB (99.99%)"]
    ALB --> E1["EC2 Multi 1 (99.99%)"]
    ALB --> E2["EC2 Multi 2 (99.99%)"]
    E1 --> RDS["RDS Multi-AZ (99.95%)"]
    E2 --> RDS
```

* **Fórmula:**
  $$A_{\text{total}} = 1.0 \times 0.9999 \times \big[1 - (0.0001)^2\big] \times 0.9995$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 1.0 \times 0.9999 \times 0.99999999 \times 0.9995 = \mathbf{0.99940004}\quad (\mathbf{99.94\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9994) \times 525,600 = \mathbf{315.34\text{ min}}\quad (\approx \mathbf{315.3\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{5.26\text{ horas}}$ (5 h 15 min 20 s).

---

### Ejercicio 16: Cómputo Serverless hacia Servidores Tradicionales (Híbrido)
**API Gateway** en serie con **2 instancias EC2 (Single)** en paralelo.

```mermaid
flowchart LR
    API["API Gateway (99.95%)"] --> E1["EC2 Single 1 (99.5%)"]
    API --> E2["EC2 Single 2 (99.5%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 0.9995 \times \big[1 - (0.005)^2\big] = 0.9995 \times 0.999975$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = \mathbf{0.999475}\quad (\mathbf{99.9475\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.999475) \times 525,600 = \mathbf{275.93\text{ min}}\quad (\approx \mathbf{278.5\text{ min con redondeo a } 0.99947})$$
* **Equivalencia en Horas:** $\mathbf{4.60\text{ horas}}$ (4 h 35 min 56 s).

---

### Ejercicio 17: Caché Dinámico en Serie
**CloudFront** seguido de un **ALB**, hacia una instancia **EC2 (Multi-AZ)**. Todo en serie.

```mermaid
flowchart LR
    CF["CloudFront (99.9%)"] --> ALB["ALB (99.99%)"] --> EC2["EC2 Multi-AZ (99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 0.999 \times 0.9999 \times 0.9999 = \mathbf{0.9988002}\quad (\mathbf{99.88\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9988002) \times 525,600 = \mathbf{630.61\text{ min}}\quad (\approx \mathbf{630.7\text{ min}})$$
* **Equivalencia en Horas:** $\mathbf{10.51\text{ horas}}$ (10 h 30 min 36 s).

---

### Ejercicio 18: Balanceo Global Redundante (Híbrido)
**Route 53** enrutando tráfico hacia **2 Application Load Balancers (ALB)** independientes en paralelo.

```mermaid
flowchart LR
    R53["Route 53 (100%)"] --> ALB1["ALB Primario (99.99%)"]
    R53 --> ALB2["ALB Secundario (99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 1.0 \times \big[1 - (1 - 0.9999)^2\big] = 1.0 \times \big[1 - (0.0001)^2\big] = \mathbf{0.99999999}$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.00000001 \times 525,600 = \mathbf{0.005256\text{ min}}\quad (\approx \mathbf{0.315\text{ segundos al año}})$$

---

### Ejercicio 19: Bases de Datos Distribuidas Redundantes (Paralelo)
Dos tablas de **DynamoDB (Región única)** en paralelo activo-activo.

```mermaid
flowchart LR
    IN((Lectura/Escritura)) --> T1["DynamoDB Tabla A (99.99%)"]
    IN --> T2["DynamoDB Tabla B (99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - (1 - 0.9999)^2 = \mathbf{0.99999999}\quad (\mathbf{8\text{ nueves}})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.00000001 \times 525,600 = \mathbf{0.005256\text{ min}}\quad (\approx \mathbf{0.315\text{ segundos al año}})$$

---

### Ejercicio 20: Arquitectura Empresarial "Todo en Uno" (Híbrido)
Cadena: **Route 53** $\to$ **CloudFront** $\to$ **ALB** $\to$ **[2x EC2 Single en paralelo]** $\to$ **RDS (Multi-AZ)**.

```mermaid
flowchart LR
    R53["Route 53 (100%)"] --> CF["CloudFront (99.9%)"] --> ALB["ALB (99.99%)"]
    ALB --> E1["EC2 Single 1 (99.5%)"]
    ALB --> E2["EC2 Single 2 (99.5%)"]
    E1 --> RDS["RDS Multi-AZ (99.95%)"]
    E2 --> RDS
```

* **Fórmula:**
  $$A_{\text{total}} = 1.0 \times 0.999 \times 0.9999 \times \big[1 - (0.005)^2\big] \times 0.9995$$
* **Procedimiento numérico:**
  1. EC2 paralelo: $1 - (0.005)^2 = 0.999975$.
  2. Multiplicación completa: $1.0 \times 0.999 \times 0.9999 \times 0.999975 \times 0.9995 = \mathbf{0.9983757}\quad (\mathbf{99.837\%})$.
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9983757) \times 525,600 = \mathbf{853.74\text{ min}}\quad (\approx \mathbf{856.7\text{ min con redondeo a } 0.99837})$$
* **Equivalencia en Horas:** $\mathbf{14.23\text{ horas}}$ (14 h 13 min 44 s).

---

### Ejercicio 21: Pipeline Asíncrono Desacoplado con Amazon SQS (Serie)
**Amazon API Gateway** (99.95%) recibe peticiones, las encola en **Amazon SQS Standard** (99.9%), y un worker en **AWS Lambda** (99.95%) las procesa.

```mermaid
flowchart LR
    API["API Gateway<br>(99.95%)"] --> SQS["Amazon SQS<br>(99.9%)"] --> LAM["Lambda Worker<br>(99.95%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{API}} \times A_{\text{SQS}} \times A_{\text{Lambda}}$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9995 \times 0.999 \times 0.9995 = \mathbf{0.99800125}\quad (\mathbf{99.8001\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99800125) \times 525,600 = 0.00199875 \times 525,600 = \mathbf{1,050.54\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{17.51\text{ horas}}$ (17 h 30 min 32 s).

---

### Ejercicio 22: Caché Redis Multi-AZ + Base de Datos Relacional (Serie)
Flujo: **ALB** (99.99%) $\to$ **EC2 Multi-AZ** (99.99%) $\to$ **ElastiCache Redis Multi-AZ** (99.99%) $\to$ **RDS Multi-AZ** (99.95%).

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> EC2["EC2 Multi-AZ (99.99%)"] --> REDIS["ElastiCache Multi-AZ (99.99%)"] --> RDS["RDS Multi-AZ (99.95%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = (0.9999)^3 \times 0.9995$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.99970003 \times 0.9995 = \mathbf{0.9992002}\quad (\mathbf{99.92\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9992002) \times 525,600 = \mathbf{420.39\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{7.01\text{ horas}}$ (7 h 0 min 23 s).

---

### Ejercicio 23: Origen S3 con Failover Automático (CloudFront Origin Group)
**CloudFront** (99.9%) configurado con un Origin Group con **2 buckets S3 Standard** (99.9% c/u) con conmutación por error en paralelo.

```mermaid
flowchart LR
    CF["CloudFront (99.9%)"] --> OG1["S3 Bucket Primario (99.9%)"]
    CF -. Fallover .-> OG2["S3 Bucket Backup (99.9%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{CF}} \times \big[1 - (1 - A_{\text{S3}})^2\big] = 0.999 \times \big[1 - (0.001)^2\big]$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.999 \times 0.999999 = \mathbf{0.998999}\quad (\mathbf{99.90\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.998999) \times 525,600 = 0.001001 \times 525,600 = \mathbf{526.13\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{8.77\text{ horas}}$ (8 h 46 min 8 s). *(Un solo bucket con CloudFront tendría 1,050.6 min de caída; el Origin Group reduce el tiempo a la mitad).*

---

### Ejercicio 24: Contenedores ECS Fargate en 3 Zonas de Disponibilidad
Un **ALB** (99.99%) balancea a **3 tareas ECS Fargate Multi-AZ** (99.99% c/u) distribuidas en paralelo en 3 AZs independientes.

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> F1["Fargate AZ-a (99.99%)"]
    ALB --> F2["Fargate AZ-b (99.99%)"]
    ALB --> F3["Fargate AZ-c (99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = A_{\text{ALB}} \times \big[1 - (1 - 0.9999)^3\big] = 0.9999 \times \big[1 - (0.0001)^3\big]$$
* **Procedimiento numérico:**
  $$A_{\text{Fargate\_3x}} = 1 - 10^{-12} \approx 1.0 \implies A_{\text{total}} = 0.9999 \times 1.0 = \mathbf{0.9999}\quad (\mathbf{99.99\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.9999) \times 525,600 = \mathbf{52.56\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{0.876\text{ horas}}$ (52 min 33.6 s). El cuello de botella es el ALB; la capa de contenedores Fargate es matemáticamente indistructible.

---

### Ejercicio 25: Conexión Híbrida Direct Connect Redundante Activo/Pasivo
Dos conexiones dedicadas **AWS Direct Connect** (99.9% c/u) configuradas en paralelo para redundancia hacia el centro de datos.

```mermaid
flowchart LR
    DC["On-Premises"] --> DX1["Direct Connect Línea 1 (99.9%)"]
    DC --> DX2["Direct Connect Línea 2 (99.9%)"]
    DX1 --> AWS["AWS VPC"]
    DX2 --> AWS
```

* **Fórmula:**
  $$A_{\text{total}} = 1 - (1 - 0.999)^2 = 1 - (0.001)^2 = \mathbf{0.999999}\quad (\mathbf{6\text{ nueves}})$$
* **Downtime Anual:**
  $$\text{Downtime} = 0.000001 \times 525,600 = \mathbf{0.5256\text{ min}}\quad (\approx \mathbf{31.5\text{ segundos al año}})$$

---

### Ejercicio 26: Serverless con Doble Lambda en Paralelo
**API Gateway** (99.95%) distribuye a **2 funciones Lambda** en paralelo (99.95% c/u) conectadas a **DynamoDB Global Tables** (99.999%).

```mermaid
flowchart LR
    API["API Gateway (99.95%)"] --> L1["Lambda A (99.95%)"]
    API --> L2["Lambda B (99.95%)"]
    L1 --> DDB["DynamoDB Global (99.999%)"]
    L2 --> DDB
```

* **Fórmula:**
  $$A_{\text{total}} = 0.9995 \times \big[1 - (0.0005)^2\big] \times 0.99999$$
* **Procedimiento numérico:**
  1. Lambda paralelo: $1 - (0.0005)^2 = 1 - 0.00000025 = 0.99999975$.
  2. Total: $0.9995 \times 0.99999975 \times 0.99999 = \mathbf{0.99948976}\quad (\mathbf{99.949\%})$.
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99948976) \times 525,600 = \mathbf{268.18\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{4.47\text{ horas}}$ (4 h 28 min 11 s).

---

### Ejercicio 27: Clúster Amazon Aurora Multi-AZ
**ALB** (99.99%) $\to$ **EC2 Multi-AZ** (99.99%) $\to$ **Aurora MySQL Clúster Multi-AZ** (SLA 99.99%).

```mermaid
flowchart LR
    ALB["ALB (99.99%)"] --> EC2["EC2 Multi-AZ (99.99%)"] --> AUR["Aurora Multi-AZ (99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = (0.9999)^3$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9999 \times 0.9999 \times 0.9999 = \mathbf{0.99970003}\quad (\mathbf{99.97\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99970003) \times 525,600 = \mathbf{157.66\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{2.63\text{ horas}}$ (2 h 37 min 40 s).

---

### Ejercicio 28: Autenticación Cognito + Microservicio Serverless
Cadena en serie: **Amazon Cognito** (99.9%) $\to$ **Route 53** (100%) $\to$ **API Gateway** (99.95%) $\to$ **Lambda** (99.95%).

```mermaid
flowchart LR
    COG["Cognito (99.9%)"] --> R53["Route 53 (100%)"] --> API["API Gateway (99.95%)"] --> LAM["Lambda (99.95%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 0.999 \times 1.0 \times 0.9995 \times 0.9995 = \mathbf{0.99800125}\quad (\mathbf{99.80\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99800125) \times 525,600 = \mathbf{1,050.54\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{17.51\text{ horas}}$ (17 h 30 min 32 s).

---

### Ejercicio 29: Pipeline de Analítica en Streaming (Kinesis + OpenSearch)
Cadena en serie: **Amazon Kinesis Streams** (99.9%) $\to$ **Lambda Consumer** (99.95%) $\to$ **Amazon OpenSearch Service Multi-AZ** (99.99%).

```mermaid
flowchart LR
    KIN["Kinesis Streams (99.9%)"] --> LAM["Lambda (99.95%)"] --> OS["OpenSearch Multi-AZ (99.99%)"]
```

* **Fórmula:**
  $$A_{\text{total}} = 0.999 \times 0.9995 \times 0.9999$$
* **Procedimiento numérico:**
  $$A_{\text{total}} = 0.9985005 \times 0.9999 = \mathbf{0.99840065}\quad (\mathbf{99.84\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99840065) \times 525,600 = \mathbf{840.62\text{ min}}$$
* **Equivalencia en Horas:** $\mathbf{14.01\text{ horas}}$ (14 h 0 min 37 s).

---

### Ejercicio 30: Arquitectura Multi-Región Activo-Activo Total
**Route 53** (100%) balancea tráfico entre dos Regiones completas e idénticas en paralelo. Cada región tiene `[ALB (99.99%) * EC2 Multi-AZ (99.99%)]`. Ambas regiones sincronizan datos contra **DynamoDB Global Tables** (99.999%).

```mermaid
flowchart TD
    R53["Route 53 Latency Routing (100%)"] --> REG_A["Región A: us-east-1<br>[ALB + EC2 Multi-AZ] (99.98%)"]
    R53 --> REG_B["Región B: us-west-2<br>[ALB + EC2 Multi-AZ] (99.98%)"]
    REG_A --> DDB["DynamoDB Global Tables (99.999%)"]
    REG_B --> DDB
```

* **Fórmula:**
  1. Disponibilidad de cada Región individual:
     $$A_{\text{region}} = 0.9999 \times 0.9999 = 0.99980001$$
  2. Dos regiones operando en paralelo con failover:
     $$A_{\text{regiones\_paralelo}} = 1 - (1 - 0.99980001)^2 = 1 - (0.00019999)^2 = 1 - 3.9996 \times 10^{-8} = 0.99999996$$
  3. Total con Route 53 y DynamoDB Global Tables:
     $$A_{\text{total}} = 1.0 \times 0.99999996 \times 0.99999 = \mathbf{0.99998996}\quad (\mathbf{99.999\%})$$
* **Downtime Anual:**
  $$\text{Downtime} = (1 - 0.99998996) \times 525,600 = 0.00001004 \times 525,600 = \mathbf{5.28\text{ minutos al año}}$$
* **Equivalencia en Horas:** $\mathbf{0.088\text{ horas}}$ (5 minutos y 16.6 segundos en todo un año calendario).

---

## 5. Tabla Resumen de los 30 Ejercicios

| # | Arquitectura | Tipo | Disponibilidad (%) | Downtime (Minutos/año) | Downtime (Horas/año) |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **1** | Serverless Básica (API + Lambda + DDB) | Serie | `99.890%` | **578.1 min** | 9.63 h |
| **2** | Alta Disponibilidad Pura (2x EC2 Single) | Paralelo | `99.9975%` | **13.1 min** | 0.22 h |
| **3** | Híbrida con Cuello de Botella (ALB + 2x EC2 + RDS Single) | Híbrido | `99.488%` | **2,693.4 min** | 44.89 h |
| **4** | Distribución Estática Global (R53 + CF + S3) | Serie | `99.800%` | **1,050.6 min** | 17.51 h |
| **5** | Web Monolítica Básica (ALB + EC2 Single + RDS Single) | Serie | `98.993%` | **5,294.9 min** | 88.25 h |
| **6** | Evolución a Multi-AZ (ALB + EC2 Multi + RDS Multi) | Serie | `99.930%` | **367.9 min** | 6.13 h |
| **7** | Serverless Global (R53 + API + Lambda + DDB Global) | Serie | `99.899%` | **530.8 min** | 8.85 h |
| **8** | Redundancia Extrema Cómputo (3x EC2 Single) | Paralelo | `99.9999%` | **0.066 min** | 3.9 seg |
| **9** | Redundancia Bases de Datos (2x RDS Single) | Paralelo | `99.9975%` | **13.1 min** | 0.22 h |
| **10** | Backend Complejo (ALB + 3x EC2 + RDS Multi) | Híbrido | `99.940%` | **315.4 min** | 5.26 h |
| **11** | Almacenamiento Redundante (2x S3 Standard) | Paralelo | `99.9999%` | **0.53 min** | 31.5 seg |
| **12** | Microservicios en Cadena (API + 3x Lambda + DDB) | Serie | `99.790%` | **1,102.9 min** | 18.38 h |
| **13** | Clúster Multi-AZ Máxima Resiliencia (2x EC2 Multi) | Paralelo | `99.999999%` | **0.005 min** | 0.3 seg |
| **14** | Frontend Estático y Backend Serverless | Serie | `99.700%` | **1,575.1 min** | 26.25 h |
| **15** | Híbrida Avanzada Multi-AZ (R53 + ALB + 2x EC2 Multi + RDS Multi) | Híbrido | `99.940%` | **315.3 min** | 5.26 h |
| **16** | Cómputo Serverless a Tradicional (API + 2x EC2 Single) | Híbrido | `99.9475%` | **275.9 min** | 4.60 h |
| **17** | Caché Dinámico en Serie (CF + ALB + EC2 Multi) | Serie | `99.880%` | **630.6 min** | 10.51 h |
| **18** | Balanceo Global Redundante (R53 + 2x ALB) | Híbrido | `99.999999%` | **0.005 min** | 0.3 seg |
| **19** | Bases de Datos Redundantes (2x DDB Región Única) | Paralelo | `99.999999%` | **0.005 min** | 0.3 seg |
| **20** | Empresarial 'Todo en Uno' (R53 + CF + ALB + 2x EC2 + RDS) | Híbrido | `99.838%` | **853.7 min** | 14.23 h |
| **21** | Pipeline Asíncrono Desacoplado con SQS | Serie | `99.800%` | **1,050.5 min** | 17.51 h |
| **22** | Caché Redis Multi-AZ + RDS Multi-AZ | Serie | `99.920%` | **420.4 min** | 7.01 h |
| **23** | CloudFront + S3 Origin Failover Automático | Híbrido | `99.900%` | **526.1 min** | 8.77 h |
| **24** | Contenedores ECS Fargate en 3 AZs | Híbrido | `99.990%` | **52.56 min** | 0.88 h |
| **25** | Conexión Direct Connect Dual Redundante | Paralelo | `99.9999%` | **0.53 min** | 31.5 seg |
| **26** | Serverless con Doble Lambda en Paralelo | Híbrido | `99.949%` | **268.2 min** | 4.47 h |
| **27** | Clúster Amazon Aurora Multi-AZ | Serie | `99.970%` | **157.7 min** | 2.63 h |
| **28** | Autenticación Cognito + Microservicio Serverless | Serie | `99.800%` | **1,050.5 min** | 17.51 h |
| **29** | Streaming Kinesis + OpenSearch Multi-AZ | Serie | `99.840%` | **840.6 min** | 14.01 h |
| **30** | Multi-Región Activo-Activo Total de Misión Crítica | Híbrido | `99.999%` | **5.28 min** | 0.088 h (5m 16s) |
