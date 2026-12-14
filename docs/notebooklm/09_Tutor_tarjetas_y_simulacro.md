# Estudio activo · Preguntas, tarjetas y guion de audio

## Plan de 30 minutos

- Minutos 0–5. Explica a quién sirve el sistema sin mencionar tecnologías. Después identifica qué dato faltaba en el proceso anterior.
- Minutos 5–15. Responde las diez tarjetas con las respuestas cubiertas. Cuando falles, vuelve a la fuente indicada y explica el concepto con otro ejemplo.
- Minutos 15–25. Resuelve el incidente con los tres integrantes. Cada uno dispone de dos minutos. Usa cuatro minutos para debatir una decisión común.
- Minutos 25–30. Repite las dos respuestas más débiles con una evidencia en pantalla.

## Tarjetas de recuperación

| Pregunta | Respuesta mínima comprobable | Fuente |
|---|---|---|
| ¿Qué cambia si falta el custodio? | El QR identifica, pero queda una responsabilidad sin asignar. Revisar proceso e historial. | 01 y 03 |
| ¿Cómo probarías que se redujo una brecha? | Comparar el mismo indicador antes y después, con población y periodo equivalentes. | 03 |
| ¿Por qué el corte demuestra optimalidad? | Acota todo flujo y coincide con uno factible. | 04 |
| ¿Cuánto se pierde en contingencia? | 1100 kg semanales, aproximadamente 35,48 % del flujo base simulado. | 04 |
| ¿Por qué hace falta numero_linea? | Permite distinguir detalles dentro del mismo movimiento. | 05 |
| ¿Una clave foránea garantiza tercera forma normal? | Asegura referencias. La normalización requiere analizar dependencias funcionales. | 05 |
| ¿Cómo sé que funcionan las cuatro APIs? | Comprobar identidad, salud y conexión por cada prefijo, además de los destinos del balanceador. | 06 |
| ¿Qué prueba una vista previa? | Que se puede ver el archivo seleccionado. Para acreditar persistencia hay que recuperarlo después. | 02 |
| ¿Qué demostraría participación bottom-up? | Sugerencia de un actor operativo, decisión modificada y resultado comprobado. | 07 |
| ¿Cómo evitar donar un residuo? | Evaluar aptitud, rechazar asignaciones incompatibles y comprobar la regla también al cerrar. | 07 y 08 |

### Tres preguntas de seguimiento

- **¿Puedo copiar un QR?** Sí. Cotejo el código, la serie y la foto con el equipo físico. Después compruebo la identidad de quien ejecutó el movimiento y la secuencia del historial.
- **¿Por qué el móvil abre su propio equipo en vez del portal?** Se imprimió una dirección local. Genero otra etiqueta desde el dominio HTTPS publicado y compruebo el acceso con una sesión nueva.
- **¿Se crean más tareas si el procesador está al 90 %?** Con el máximo predeterminado de una tarea por servicio se mantiene ese límite. Enseño los parámetros efectivos de ECS y su métrica antes de afirmar que existe capacidad de crecimiento.

## Pregunta de control sobre la entrega

**Pregunta corta. ¿Puede el auditor resolver la discrepancia cerrando otra vez el expediente?** Solo puede consultarlo. Volver a registrar el destino duplicaría una decisión de negocio. Primero se identifica el evento y se comprueba si se entregó.

**Si el portal dice «cerrado» y el informe dice «en seguimiento», ¿cómo lo explico?** Busca el mismo QR en el historial, la evaluación, el destino y los eventos. Un cambio de estado aislado o los eventos de fotografía no acreditan el destino. La primera consulta en AWS mostró dos eventos fotográficos en cada uno de cuatro informes discrepantes. Si existe FINAL_DESTINATION_RECORDED en la aplicación, comprueba su entrega a DynamoDB y vuelve a consultar el informe. Contrasta las fichas 02 y 08.

## Simulacro interdisciplinario

El expediente de G8-001 muestra cero fotografías. El equipo de logística necesita despachar hoy, la ruta ha perdido capacidad y el tablero indica que la mayoría de equipos son reutilizables. La comunidad solicita una donación. ¿Qué harían?

**Respuesta de referencia.** Daniel distingue vista previa, confirmación de subida y lectura del expediente. Ihair revisa service_status, autorización, objeto y registros. Matias consulta la referencia en evidencia y el diagnóstico, y recalcula capacidad con datos de origen comprobado. El responsable de destino comprueba aptitud y custodia antes de autorizar. Una tasa agregada del tablero carece de poder para determinar el destino de este equipo. Registrar el incidente y repetir la consulta tras la corrección.

## Instrucciones listas para copiar

**Audio de repaso**

> Prepara una conversación en español entre un docente y un operador de acopio. Sigue un único equipo desde la recepción. Define cada sigla al hablar. Incluye una equivocación sobre el tablero y otra sobre el grafo de ejemplo. Da tiempo para pensar y corrige usando la fuente. Termina con cinco preguntas breves.

**Examen con corrección**

> Haz diez preguntas abiertas, dos por materia, una a la vez. Espera mi respuesta. Puntúa de cero a cuatro, un punto por concepto, aplicación, evidencia y límite. Identifica el archivo que justifica tu corrección. Al final genera tres tarjetas solo sobre mis fallos. Esta escala es de práctica.

**Estudio en inglés**

> Entrevístame en inglés sobre el pitch. Pregunta por el beneficiario, el costo de una donación fallida y la decisión que cambiaría tras un piloto. Después de mi respuesta, corrige una frase en inglés sencillo y explica el concepto en español.

**Auditoría de fuentes**

> Haz una tabla con requisito, entrega histórica, código actual, comprobación y pendiente. Busca especialmente la versión EC2, las 51 tablas, los movimientos, el cálculo desde RDS, los datos del tablero y la participación comunitaria. Si falta evidencia marca pendiente y cita el apartado pertinente. Pide que separe la revisión inicial 2966ca3 de las correcciones v004, v005, las revisiones 17 a 21 y la lectura local del QR y que explique por qué un informe de AWS requiere otra prueba.
