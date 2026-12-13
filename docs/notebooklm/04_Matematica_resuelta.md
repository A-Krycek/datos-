# Matemática discreta · Del diagnóstico al corte mínimo

## Cinco reglas traducidas a lógica

Sea P la condición inicial y Q la exigencia. La implicación P → Q equivale a ¬P ∨ Q. El único contraejemplo es P verdadera con Q falsa. Para probar cada fila construye un caso que cumpla P y viole Q.

| Regla del documento rector, p. 11 | P | Q | Contraejemplo |
|---|---|---|---|
| RN-01 | Se acepta el alta | El código es único y se conserva historial | El sistema admite dos equipos con el mismo código. |
| RN-02 | Se registra una evaluación | El actor es técnico autorizado | Un visitante emite un diagnóstico. |
| RN-03 | Se cierra un movimiento | Constan origen, destino, responsable y evidencia | El movimiento queda cerrado sin responsable. |
| RN-04 | El diagnóstico es no recuperable | Se excluye la asignación a beneficiarios | Se autoriza donación del equipo descartado. |
| RN-05 | Se acepta un envío | El flujo acumulado de la arista cabe en la capacidad disponible del periodo | Se autorizan 410 kg en una ruta limitada a 400 kg. |

| P | Q | P → Q | P y ¬Q |
|---|---|---|---|
| V | V | V | F |
| V | F | F | V |
| F | V | V | F |
| F | F | V | F |

**Pregunta trampa.** Si el equipo es recuperable, ¿debe donarse? RN-04 prohíbe una combinación. Para obligar o autorizar una entrega aún hacen falta otros criterios. La implicación inversa requiere justificación independiente.

## Conjuntos y relaciones

D agrupa dispositivos y C centros. La ubicación actual puede modelarse como una función parcial de D en C si cada equipo tiene como máximo un centro actual. El historial necesita además tiempo o secuencia. En dispositivos con categoría definida, «tener la misma categoría» es reflexiva, simétrica y transitiva. Para llamar orden parcial a la relación de alcanzabilidad entre estados hay que demostrar reflexividad, antisimetría y transitividad. Un ciclo entre estados distintos invalidaría la antisimetría.

## Ejercicio resuelto con el grafo de ejemplo

En G = (V, E), V contiene campus, taller, destinos, superfuente y supersumidero. E son rutas dirigidas. Cada ruta tiene capacidad c y flujo f, con 0 ≤ f ≤ c. En cada nodo interior entra tanto como sale por semana. Edmonds–Karp usa búsqueda en anchura (BFS, Breadth-First Search) para encontrar un camino aumentante en la red residual. Las aristas inversas permiten reasignar flujo. Su cota temporal es O(|V| × |E|²).

| Trayecto de un flujo factible | Base, kg/semana | Contingencia, kg/semana |
|---|---:|---:|
| Matriz → reciclaje | 1500 | 400 |
| Matriz → taller → reciclaje | 1000 | 1000 |
| Granados → taller → fundación | 600 | 600 |
| Total | 3100 | 2000 |

El taller recibe 1600 y entrega 1000 + 600. Sus entradas admiten 1200 desde Matriz y 800 desde Granados. En el escenario base, Matriz usa 2500 de 5000 y Granados 600 de 1500. Otros repartos pueden alcanzar el mismo máximo.

**¿Cómo pruebo que nadie puede transportar más?** Dejo superfuente, ambos campus y taller en un lado del corte. Los dos destinos y el supersumidero quedan en el otro. Cruzan la ruta directa y las dos salidas del taller. Suman 1500 + 1000 + 600 = 3100. El flujo factible alcanza esa cota, así que es máximo y el corte es mínimo. En contingencia el corte vale 400 + 1000 + 600 = 2000. La reducción es 1100 / 3100 × 100 ≈ 35,48 %.

**Repregunta.** ¿Ayuda ampliar la entrada de Granados al taller? El corte anterior conserva la misma capacidad y el flujo previo sigue siendo factible. La mejora aislada aporta cero. Si se amplía la salida del taller a la fundación en 100 kg, Granados puede mandar 700, la fundación admite 1000 y el nuevo total base alcanza 3200 kg por semana.

## Cómo distinguir prueba matemática y prueba de integración

Desde v003 el servicio consulta arista_red y el portal dibuja el detalle devuelto. Una arista saturada puede quedar fuera del corte mínimo. Para identificar el corte mira cuáles van desde la partición de la fuente a la del sumidero. Si faltan rutas activas, la API responde 503 y el portal muestra N/D. La marca es_ejemplo distingue datos de práctica.

**Prueba local de integración.** En PostgreSQL 16 se cargaron las nueve rutas de campus en una base temporal. Al reducir la ruta directa de 1500 a 900, el máximo pasó de 3100 a 2500 kg/semana. En contingencia se conserva el límite de 400 y el total de 2000. La caída relativa ahora es 20 %. Repetir la migración conservó la modificación. Para CP-09 falta demostrar la misma relación en RDS.

## Quito es otro ejercicio

La copia revisada red_logistica_quito_corregida.json conserva los nodos y aristas de Quito. Con límites solo en aristas, el corte suma 1400 del taller, 1300 del gestor y 300 de la ruta hacia disposición segura. El máximo es 3000 kg/semana. Si se exige capacidad máxima por nodo, se divide cada nodo limitado en entrada y salida unidas por su capacidad. El taller admite 1200 y el máximo baja a 2800. Las pruebas comparan flujo y corte en ambas variantes. Los 3100 pertenecen al ejercicio de los campus.
