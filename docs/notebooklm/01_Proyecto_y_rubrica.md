# EcoRAEE · Proyecto, requisitos y responsabilidad de cada integrante

RAEE significa residuos de aparatos eléctricos y electrónicos. En la situación inicial, la información de una computadora podía quedar repartida entre actas, fotos y hojas de cálculo. La propuesta es poder reconstruir su recorrido con un identificador único, decisiones autorizadas y un expediente consultable. El producto mínimo viable (MVP) permite evaluar parte de ese proceso. La adopción institucional se mide con datos de campo.

## Cómo encontrar la respuesta en el documento rector

| Páginas impresas del PDF de quinto semestre | Pregunta que resuelven |
|---|---|
| 5–8 | ¿Cuál es el escenario, su alcance y la contribución de las cinco materias? |
| 9–11 | ¿Qué requisitos funcionales (RF), atributos de calidad (RNF) y reglas de negocio (RN) se evalúan? |
| 12–15 | ¿Qué actores, procesos, datos, servicios y controles necesita la solución? |
| 16–20 | ¿Qué entrego y con qué casos de prueba (CP) lo compruebo? |
| 21 a 26 | Rúbricas en orden de matemática, nube, bases de datos, innovación, arquitectura empresarial e integración global. |
| 27–30 | Conclusiones, diagramas y lista de verificación final. |

## El mismo equipo visto desde las cinco materias

Ejemplo ficticio G8-001. El centro recibe una computadora de 8 kg y el técnico la declara no recuperable. El expediente conserva el diagnóstico, el equipo no es apto para donación y logística debe documentar el destino correspondiente. Para comprobar la regla hay que intentar la combinación prohibida y comprobar que tampoco pueda registrarse por otra operación.

| Materia y requisitos | Decisión defendible | Evidencia y pregunta crítica |
|---|---|---|
| Arquitectura empresarial RF-AE-01 a 06 | Asignar custodios y separar recepción, evaluación y cierre. | D1–D6, brechas y gobierno. ¿Quién autoriza una excepción y deja constancia? |
| Matemática RF-MD-01 a 05 | Expresar restricciones con lógica y evaluar capacidad con un grafo dirigido. | Tabla de verdad y dos escenarios. ¿La ruta que admite 8 kg también es un destino permitido? |
| Datos RF-BD-01 a 07 | Conservar las referencias y evitar transferencias incompletas. | Comparar clave compuesta, transacción y plan de consulta con la versión ejecutada. |
| Nube RF-CL-01 a 07 | Distribuir servicios y separar registros de archivos. | Verificar cuatro rutas, roles, alarmas y costo. ¿Se puede volver a abrir la foto después del registro? |
| Innovación RF-IN-01 a 05 | Evitar que el receptor herede un residuo inutilizable. | Probar el rechazo por diagnóstico y entrevistar al receptor para evaluar utilidad. |

## Equipo y límites de la demostración

- **Matias Herrera** prepara la integridad de datos y el cálculo de capacidad. Entrega a Daniel un centro activo y revisa con Ihair la migración.
- **Ihair Llamuca** coordina infraestructura, microservicios, permisos y eventos. Entrega las salidas del entorno y verifica qué revisión quedó operativa.
- **Daniel Pazmiño** prepara el portal y las pruebas de usuario. Entrega al resto el QR de la prueba para que puedan buscar la misma operación.

Son responsabilidades de preparación. Cada integrante debe mencionar el trabajo que realizó y respaldarlo con un cambio, prueba o entrega concreta.

## Seis preguntas de integración

1. RF-INT-01. ¿Qué rol acepta y cuál rechaza la misma operación? Guardar ambos resultados.
2. RF-INT-02. ¿Se puede recuperar un movimiento en otra sesión? Contrastar la pantalla con la persistencia del manifiesto.
3. RF-INT-03. ¿La secuencia enlaza ingreso, evaluación y destino, con responsable y fecha?
4. RF-INT-04. ¿Al cambiar la capacidad de una arista de prueba en la base cambia el cálculo? Ver CP-09.
5. RF-INT-05. ¿Coincide el porcentaje de donación del tablero con los destinos de tipo 1 divididos por el total de equipos activos?
6. RF-INT-06. ¿Otro integrante puede reproducir la prueba con el commit, configuración de ejemplo y datos sintéticos?

**Ensayo.** Explica en 45 segundos qué pierde la institución si solo guarda la última ubicación. Una buena respuesta identifica qué pregunta queda sin resolver, qué registro la resuelve, quién lo produce y cómo verificarlo.
