# 02. ESTRUCTURAS MATEMÁTICAS DISCRETAS — DOCUMENTACIÓN DE DECISIONES, EJECUCIÓN Y DEFENSA

[Ejercicio resuelto y tabla de verdad](../notebooklm/04_Matematica_resuelta.md) · [Servicio actual](../../produccion/microservices/network-service/app/main.py). Los ejemplos de la Parte II ilustran el modelo previo. Para CP-09 hace falta verificar la procedencia de las aristas en la base, porque el servicio también puede resolver un grafo de respaldo.

**Asignatura:** Estructuras Matemáticas Discretas  
**Requisitos Asociados:** `RF-MD-01` a `RF-MD-05`, `CP-07`, `CP-08`, `CP-09`  
**Artefactos en el Repositorio:**
* [`math/01_formalizacion_matematica_rf_md_02.md`](../../archivo_academico/math/01_formalizacion_matematica_rf_md_02.md)
* [`math/02_demostracion_manual_flujo_maximo.md`](../../archivo_academico/math/02_demostracion_manual_flujo_maximo.md)
* [`math/edmonds_karp.py`](../../archivo_academico/math/edmonds_karp.py)
* [`math/datasets/red_logistica_quito.json`](../../archivo_academico/math/datasets/red_logistica_quito.json)
* [`backend/app/algorithms/edmonds_karp.py`](../../versiones_academicas/parte_ii/backend/app/algorithms/edmonds_karp.py) y [`backend/app/routers/network.py`](../../versiones_academicas/parte_ii/backend/app/routers/network.py)

---

## 1. El POR QUÉ de Cada Decisión Matemática

### 1.1 ¿Por qué formalizar las reglas de negocio en Lógica Proposicional (`RF-MD-01`) antes de programar?
* **Decisión:** Traducir las reglas operativas (`RN-01` a `RN-08`) a proposiciones atómicas ($p, q, r$), implicaciones lógicas y tablas de verdad.
* **Por qué:** El lenguaje natural es ambiguo. Al formalizar por ejemplo la regla `RN-04` (*"Un dispositivo no recuperable no puede asignarse a un beneficiario"*) como $(p \land q) \rightarrow \neg r$, se detecta de forma matemática exacta en la tabla de verdad la única combinación prohibida ($p=\text{V}, q=\text{V}, r=\text{V} \implies \mathbf{F}$), la cual se convierte directamente en una restricción `CHECK`/trigger en SQL y en validación HTTP en FastAPI.

### 1.2 ¿Por qué modelar los estados como un Orden Parcial (POSET / Diagrama de Hasse) y las categorías como Relación de Equivalencia?
* **Por qué (`~_cat`):** La relación $d_i \sim_{cat} d_j \iff \text{categoria}(d_i) = \text{categoria}(d_j)$ es reflexiva, simétrica y transitiva. Esto demuestra matemáticamente que el inventario se divide en **clases de equivalencia disjuntas** (Computadoras, Monitores, Tablets, Teléfonos, Routers, Otros), garantizando que ningún dispositivo pueda pertenecer a dos categorías a la vez ni quedar huérfano en reportes de masa.
* **Por qué (`(S, <=)`):** El ciclo de vida de trazabilidad ($s_0 \text{ Registrado} \preceq \dots \preceq s_6 \text{ Cerrado}$) cumple reflexividad, **antisimetría** y transitividad. La antisimetría formaliza la inmutabilidad: impide bucles o regresiones arbitrarias una vez alcanzado un estado terminal, lo que justifica nuestra máquina de estados y baja lógica.

### 1.3 ¿Por qué elegir el algoritmo de Edmonds-Karp en lugar de Ford-Fulkerson genérico (DFS)?
* **Decisión:** Implementar **Edmonds-Karp** (`EdmondsKarpFlowNetwork` usando búsqueda en anchura **BFS**).
* **Por qué:** Ford-Fulkerson genérico con búsqueda en profundidad (DFS) tiene complejidad $O(E \cdot |f^*|)$, que depende del valor numérico de las capacidades y en casos patológicos puede realizar miles de iteraciones aumentando el flujo de 1 en 1. **Edmonds-Karp**, al elegir siempre el camino aumentante más corto en número de aristas mediante BFS, garantiza una cota polinómica independiente de las capacidades: **$O(V \cdot E^2)$**.

### 1.4 ¿Por qué introducir nodos virtuales (Superfuente $s^*$ y Supersumidero $t^*$)?
* **Por qué:** Nuestra red logística tiene múltiples puntos de generación/acopio inicial (`CAMPUS_MATRIZ`, `CAMPUS_GRANADOS`) y múltiples destinos terminales (`GESTOR_RECICLAJE`, `FUNDACION_SOCIAL`). El problema clásico de flujo máximo exige un único origen y un único destino; agregar $s^*$ conectado a los orígenes y $t^*$ desde los destinos reduce un problema multi-fuente/multi-sumidero al modelo estándar sin alterar las capacidades reales de la red.

---

## 2. El CÓMO se Ejecutó Todo (Paso a Paso Real)

1. **Formalización de Conjuntos y Funciones (`01_formalizacion_matematica_rf_md_02.md`):**
   * Se definieron formalmente los conjuntos $A$ (Actores particionados disjuntamente en $A_{gen}, A_{int}, A_{ext}$), $D$ (Dispositivos con peso en $\mathbb{R}^+$), $H$ (Categorías), $C$ (Centros), $K$ (Clasificaciones particionadas en $K_{social}$ y $K_{industrial}$) y $S$ (Estados).
   * Se definió la función de evaluación $f_{eval}: D_{eval} \to K$ y la función unívoca de localización atómica $f_{inv}: D_{activo} \to C$ (que formaliza `RN-06`).
2. **Validación Manual Paso a Paso (`02_demostracion_manual_flujo_maximo.md`):**
   * Sobre la topología de Quito/UIDA de 7 vértices y 9 aristas, se ejecutó BFS manualmente en 5 iteraciones:
     * Iteración 1: $s^* \to \text{MATRIZ} \to \text{RECICLADOR} \to t^*$ ($\Delta_1 = 1500\text{ kg}$).
     * Iteración 2: $s^* \to \text{MATRIZ} \to \text{TALLER} \to \text{RECICLADOR} \to t^*$ ($\Delta_2 = 1000\text{ kg}$).
     * Iteración 3: $s^* \to \text{MATRIZ} \to \text{TALLER} \to \text{BENEFICIARIO} \to t^*$ ($\Delta_3 = 200\text{ kg}$).
     * Iteración 4: $s^* \to \text{GRANADOS} \to \text{TALLER} \to \text{BENEFICIARIO} \to t^*$ ($\Delta_4 = 400\text{ kg}$).
     * Iteración 5: Sin caminos residuales $\implies$ **Flujo Máximo = $3,100.00\text{ kg/semana}$**.
   * **Corte Mínimo:** Partición $S = \{s^*, \text{MATRIZ}, \text{GRANADOS}, \text{TALLER}\}$ y $T = \{\text{RECICLADOR}, \text{BENEFICIARIO}, t^*\}$, con aristas de corte que suman $1500 + 1000 + 600 = 3100.00\text{ kg/semana}$, comprobando $\max |f| = \min C(S,T)$.
3. **Implementación y Conexión a Base de Datos (`edmonds_karp.py` y `network.py`):**
   * En `GET /api/v1/network/optimize-flow?escenario=BASE|CONTINGENCIA`, el backend consulta dinámicamente `SELECT * FROM arista_red WHERE activa = 1` desde la BD (con topología estándar de respaldo si está vacía).
   * Compara **Escenario BASE** ($3,100.00\text{ kg/sem}$) contra **Escenario CONTINGENCIA** (reducción de arista `CAMPUS_MATRIZ -> GESTOR_RECICLAJE` de $1500$ a $400\text{ kg}$), obteniendo un flujo máximo de **$2,000.00\text{ kg/sem}$** (impacto de $-35.5\%$).
   * Verificado automáticamente en `test_api_plan.py` (Prueba 16 `[PASS]`).

---

## 3. Posibles Preguntas de los Profesores (Defensa) y Respuestas Clave

1. **¿Qué garantiza matemáticamente que el algoritmo Edmonds-Karp encontró la solución óptima global y no un máximo local?**  
   * **Respuesta:** El **Teorema de Flujo Máximo y Corte Mínimo (Ford-Fulkerson)**: cuando en el grafo residual $G_f$ ya no existe ningún camino aumentante de $s^*$ a $t^*$, los vértices alcanzables definen un corte $(S, T)$ cuya capacidad $C(S, T)$ es idéntica al flujo obtenido ($3100 = 1500 + 1000 + 600$). Como ningún flujo puede superar la capacidad de ningún corte, el flujo alcanzado es matemáticamente máximo.

2. **¿Por qué su implementación añade "aristas residuales inversas" con capacidad inicial 0 en `add_edge()`?**  
   * **Respuesta:** Porque el grafo residual necesita permitir **cancelación o redirección de flujo**. Si una iteración temprana envía flujo por una arista y luego descubre una ruta mejor usando otro desvío, enviar flujo por la arista inversa equivale matemáticamente a restar flujo de la arista directa ($c_f(v,u) = f(u,v)$) para redistribuir capacidad sin reiniciar el algoritmo.

3. **En términos operativos del negocio EcoRAEE, ¿qué significa el "Corte Mínimo" calculado en su caso?**  
   * **Respuesta:** Identifica exactamente los **cuellos de botella** reales de la red. En nuestro escenario base, las aristas del corte mínimo son `(MATRIZ -> RECICLADOR)`, `(TALLER -> RECICLADOR)` y `(TALLER -> BENEFICIARIO)`. Eso indica a logística que de nada sirve ampliar el acopio en Campus Matriz ($5000\text{ kg}$) o Granados ($1500\text{ kg}$) si no se amplía primero la capacidad de salida del Taller Técnico Lab-300 y el flete hacia el reciclador.

4. **¿Qué diferencia hay entre una relación de equivalencia y una relación de orden parcial dentro de su modelo?**  
   * **Respuesta:** La clasificación por categoría (`~_cat`) es **simétrica** (si A es Monitor y B es Monitor, A se relaciona con B y B con A), lo que crea particiones disjuntas. En cambio, la trazabilidad de estados `(S, <=)` es **antisimétrica** (si `REGISTRADO` precede a `EVALUADO`, `EVALUADO` no puede preceder a `REGISTRADO`), lo que modela una dirección temporal irreversible mediante un Diagrama de Hasse.

5. **¿Cómo se implementa la regla lógica `RN-04` mediante contraposición en la base de datos y API?**  
   * **Respuesta:** La implicación $(p \land q) \rightarrow \neg r$ es lógicamente equivalente a $r \rightarrow \neg(p \land q)$ y en conjuntos a $f_{eval}(d) \in K_{industrial} \implies g_{dest}(d) \notin T_{social}$. En la BD, el trigger `TRG_PREVENIR_CIERRE_SIN_DESTINO_FINAL` y las validaciones de `devices.py` bloquean la asignación si se intenta enviar hardware `NO_RECUPERABLE` a un beneficiario social.

6. **¿Cuál es la complejidad temporal de su algoritmo y por qué eligieron BFS en `_bfs_augmenting_path`?**  
   * **Respuesta:** Su complejidad es $O(V \cdot E^2)$. Elegimos BFS porque garantiza encontrar el camino aumentante con menor número de saltos; eso hace que la distancia en aristas desde la fuente nunca disminuya y asegura que una arista pueda ser crítica a lo sumo $O(V)$ veces, evitando el riesgo exponencial o no-terminante de DFS con capacidades reales.

7. **¿Por qué los datos de nodos y aristas vienen de la base de datos (`arista_red`) en lugar de estar fijos en un script?**  
   * **Respuesta:** Para cumplir el criterio de integración `RF-INT-04` / `CP-09`: si un administrador modifica en la BD la capacidad semanal de un centro o inactiva una ruta (`activa = 0`), el cálculo de flujo máximo se recalcula dinámicamente sin tocar el código fuente Python.

8. **¿Qué ocurre en su Escenario 2 (Contingencia Vial) y cómo se interpreta?**  
   * **Respuesta:** Al estrangular la ruta directa `CAMPUS_MATRIZ -> GESTOR_RECICLAJE` de $1500\text{ kg}$ a $400\text{ kg}$, el flujo máximo cae de $3100$ a $2000\text{ kg/sem}$ ($-35.5\%$). Aunque el Taller tiene capacidad ociosa en su entrada, sus salidas hacia reciclador/beneficiario ya están saturadas, por lo que los $1100\text{ kg}$ bloqueados no pueden redirigirse por el taller y requieren fletes auxiliares directos.

9. **¿Qué restricciones debe cumplir una función $f$ para ser un "flujo válido" en la red $\mathcal{N}$?**  
   * **Respuesta:** Debe cumplir tres axiomas: 1) **Restricción de capacidad:** $0 \le f(u,v) \le c(u,v)$ (`RN-05`); 2) **Conservación de flujo:** todo lo que entra a un nodo intermedio sale de él ($\sum f(u,v) = \sum f(v,u)$); y 3) **No negatividad / Antisimetría:** $f(u,v) = -f(v,u)$ en la matriz residual.

10. **¿Cómo validaron que el código Python (`edmonds_karp.py`) no tenía errores de redondeo o implementación?**  
    * **Respuesta:** Contrastando el resultado exacto de la ejecución automatizada (Prueba `CP-07` / Prueba 16 en `test_api_plan.py` que da `3100.0 kg/sem`) contra nuestra demostración manual escrita paso a paso en `02_demostracion_manual_flujo_maximo.md`, obteniendo identidad exacta tanto en flujo total como en aristas saturadas y particiones $(S, T)$.
