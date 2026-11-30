# ADR-003: Algoritmo de Flujo Máximo Edmonds-Karp para Optimización Logística

**Estado:** Aprobado  
**Fecha:** Octubre - Noviembre 2026  
**Decisores:** Equipo EcoRAEE Cloud  

---

## 1. Contexto y Problema
El ecosistema logístico de Quito cuenta con centros de recepción, centros de transferencia, plantas de reacondicionamiento y gestores de reciclaje con capacidades máximas de procesamiento semanal en kilogramos. Se requiere modelar la red como un grafo dirigido $G=(V, E)$ y calcular el flujo máximo permisible para evitar cuellos de botella y saturación de transporte.

## 2. Decisión
* Se implementó el algoritmo de **Edmonds-Karp** (variación de Ford-Fulkerson basada en BFS con complejidad temporal $O(V \cdot E^2)$).
* Se expuso el cálculo mediante el endpoint `GET /api/v1/network/optimize-flow?escenario={nombre}`.
* Los nodos y aristas con sus respectivas capacidades se leen dinámicamente desde la base de datos relacional para garantizar que el modelo matemático refleje la realidad transaccional del sistema.
* El algoritmo identifica simultáneamente el **Flujo Máximo**, las **Aristas Saturadas** y el **Corte Mínimo (Min-Cut)** que señala los cuellos de botella exactos de la red.

## 3. Consecuencias
* Permite comparar escenarios (e.g., Operación Estándar con 3,100 kg/semana vs. Escenario de Emergencia/Sobrecarga).
* Soporta la toma de decisiones basada en datos matemáticos formales para el comité de arquitectura y coordinación logística.
