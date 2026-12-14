# EcoRAEE Cloud · Cómo estudiar con NotebookLM

Edición del 13 de diciembre de 2026 · Grupo 8. El caso conductor es una computadora retirada del campus. Llega a un centro, se identifica, se evalúa y se entrega a un destino compatible. El reto consiste en demostrar qué ocurrió en cada etapa.

## Primera sesión de estudio · 45 minutos

**Versión de referencia del 13 de diciembre de 2026.** Base [394a3d0](https://github.com/A-Krycek/datos-/commit/394a3d087e261d722966d8456651aa0589649951), incluidas las revisiones 18, 20 y 21, más etiquetas QR verificadas localmente. El esquema sigue en v005. La [ficha 08](08_Pruebas_y_brechas.md) separa las pruebas de laboratorio de las observaciones en AWS.

**Ensayo corto.** Elige dos equipos. Descarga sus etiquetas, lee la segunda con una sesión de auditor y comprueba que coincide el modelo. Explica cómo se valida el acceso, por qué un QR copiado no prueba la custodia y qué falta verificar en AWS. Repasa las fichas 02, 06 y 08.

| Minutos | Abre | Explica sin leer |
|---|---|---|
| 0–5 | [01 · Problema y requisitos](01_Proyecto_y_rubrica.md) | Qué pierde la institución si solo conoce la última ubicación del equipo. |
| 5–15 | [02 · Recorrido](02_Recorrido_API_y_pantallas.md) y [05 · Datos](05_Datos_y_correcciones.md) | Quién registra, quién decide y qué filas demuestran el cierre. |
| 15–25 | [03 · Caso empresarial](03_Arquitectura_en_un_caso.md) y [glosario](../arquitectura_empresarial/GLOSARIO_DEFENSA_ECORAEE.md) | Un problema, su objetivo, la brecha, una decisión, el riesgo residual y cómo medirlo. |
| 25–30 | [04 · Matemática](04_Matematica_resuelta.md) | Por qué el corte limita la red y qué representa perder 1100 kg por semana. |
| 30–38 | [06 · Nube](06_Nube_costos_y_disponibilidad.md) y [08 · Pruebas](08_Pruebas_y_brechas.md) | Qué demuestra cada servicio y cómo investigar un acta que el informe todavía desconoce. |
| 38–45 | [07 · Innovación](07_Innovacion_y_diferenciadores.md) y [09 · Preguntas](09_Tutor_tarjetas_y_simulacro.md) | Un beneficio para el receptor, una decisión que podría cambiar y la evidencia que pedirías. |

**Apertura oral.** «EcoRAEE ayuda a reconstruir el recorrido de un aparato retirado. Recepción registra el equipo y la foto. El técnico evalúa si puede reutilizarse. Administración o logística registra la entrega. Auditoría comprueba que coincidan el expediente, el acta y el informe. Si discrepan, investigamos el mismo código en los dos registros antes de dar el caso por verificado».

**Cuatro distinciones para la defensa**

- La aplicación modular tiene cuatro servicios. EC2 con PM2 pertenece a una etapa previa. La arquitectura final propone contenedores en ECS Fargate y funciones Lambda.
- El modelo académico de SQL Server declara 51 tablas. La base modular limpia tiene 16, incluidas dos técnicas. Son modelos con alcances distintos.
- Los 3100 y 2000 kg por semana son capacidades calculadas en la red de ejemplo. Para medir lo transportado hacen falta manifiestos y recepciones.
- El portal y los cuatro servicios respondieron. Los cuatro informes de cierre consultados en la primera revisión discrepaban del expediente. La repetición privada quedó pendiente. No presentes ese hallazgo como resuelto ni como un recuento actual.

Para profundizar en las 16 semanas, consulta la [guía de defensa](../arquitectura_empresarial/GUIA_DEFENSA_ECORAEE.md) y el [banco de 31 preguntas](../arquitectura_empresarial/ESTUDIO_POR_UNIDADES.md).

## Qué cargar según el objetivo

Abre el [índice de las 31 fuentes](INDICE_DE_FUENTES.md) para localizar cada archivo. En un cuaderno nuevo añade los archivos de texto de la selección vigente y el PDF general de quinto semestre. Para una sesión específica, selecciona solo las fuentes indicadas. Si tu cuaderno conserva fuentes antiguas, desmárcalas para el ensayo actual. Cuando se actualice un archivo local, incorpora la revisión y comprueba el título de la fuente activa. [Ayuda de NotebookLM](https://support.google.com/gemininotebook/answer/16215270?co=GENIE.Platform%3DDesktop&hl=es)

| Objetivo | Fuentes a combinar | Producto de la sesión |
|---|---|---|
| Entender el proyecto desde cero | 01, 02 y el glosario 03 | Explicación oral de un minuto del recorrido de un equipo |
| Defender Arquitectura Empresarial | 03 y diagnóstico AS-IS | Problema, objetivo, brecha, decisión, riesgo e indicador |
| Resolver Matemática Discreta | 04 y la prueba CP-09 de 08 | Cálculo manual del flujo y explicación del cuello de botella |
| Defender Bases de Datos | 05, diagrama EER e informe de fase 3 | Justificar una clave, una transacción y un índice |
| Preparar la demostración cloud | 02, 06, 08 y consigna de nube | Un solo QR, tres participantes, evidencias locales y de AWS diferenciadas |
| Preparar Innovación | 07 y material de actores | Argumentar la decisión ética y ensayar el pitch en inglés |
| Simular el tribunal | 01, 08 y 09, más la materia elegida | Preguntas individuales con repreguntas y corrección |

## Qué fuente tiene autoridad

Para los requisitos usa el PDF de quinto semestre y la consigna de cada actividad. Para lo entregado cita el documento de esa fase. Para la implementación consulta el código y las pruebas identificadas en las fichas. Para afirmar que algo funcionó en AWS pide una evidencia del entorno con fecha y versión. Si una fuente antigua describe EC2 y una nueva describe Fargate, explica la evolución y el estado de comprobación de cada una.

**Instrucción para pegar en el chat del cuaderno**

> Explícame EcoRAEE como a un estudiante de quinto semestre. Desarrolla las siglas la primera vez, en inglés y en español. Para cada afirmación indica si es requisito, diseño, implementación, prueba observada o propuesta. Cita el archivo y el apartado que la respalda. Si dos fuentes discrepan, explica qué versión describe cada una. Si falta evidencia, dime cómo obtenerla. Para una defensa, haz una pregunta a la vez, espera mi respuesta y luego señala un acierto, una imprecisión y una repregunta. Evita inventar resultados, cifras, permisos y testimonios.

**Prueba de calidad del cuaderno.** Pregunta «¿Qué demuestra obtener 3100 kg por semana?». La respuesta debe distinguir los datos académicos de campus cargados en la base de una medición real y de una prueba en RDS. Después pregunta «¿Qué evidencia permite afirmar que el equipo llegó al beneficiario?». Espera una referencia al destino, fecha, receptor y evidencia verificable, además del historial.
