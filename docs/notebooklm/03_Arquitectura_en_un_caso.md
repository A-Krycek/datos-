# Arquitectura empresarial · Ensayo con un equipo y seis vistas

**Problema P-05.** Una persona pregunta por la foto y el acta de una computadora retirada. La persona que tomó la foto ya no está disponible. Antes de diseñar una pantalla, decide quién debe poder contestar y con qué evidencia.

| Vista de la segunda entrega | Pregunta del profesor | Cómo responder |
|---|---|---|
| D1 Capacidades | ¿Qué necesita saber hacer la institución? | Recuperar un expediente y justificar la custodia aunque cambie el operador. |
| D2 Proceso | ¿Cuándo debe aparecer la evidencia? | En recepción se identifica el equipo y se vincula la primera foto. En el cierre se verifica la entrega. Una excepción debe tener responsable. |
| D3 Información | ¿Qué vínculo conserva el sentido del archivo? | La identidad del dispositivo conecta evidencia, autor, fecha y estado. Una huella digital ayuda a comprobar integridad. |
| D4 Aplicaciones | ¿Qué componente responde? | Dispositivos reúne el expediente y consulta a Evidencias. Si este último falla, el estado de la consulta debe distinguirse de la ausencia de fotos. |
| D5 Tecnología | ¿Dónde se almacena? | En el diseño de nube, los objetos se guardan en S3 y su referencia en PostgreSQL. El diseño de EC2 antecede a las tareas de Fargate. |
| D6 Integración | ¿Cómo demuestra valor? | Relaciona P-05 con OBJ-05, B-03 e INI-03 para cubrir la evidencia, y con B-06 e INI-06 para controlar el acceso. |

**Repregunta sobre KPI-04.** En un ejemplo de 20 equipos, 18 tienen alguna foto y 12 tienen evidencia de ingreso y cierre. La cobertura de al menos una foto es 90 %. La cobertura de ambas etapas es 60 % del total. Para evaluar cierres vencidos hace falta conocer cuántos equipos ya debían cerrarse. Cambiar el denominador cambia la pregunta.

**Riesgo y gobierno.** La versión modular requiere una foto antes del traslado y del cierre. Una foto de ingreso reutilizada no prueba por sí sola la entrega. Llevar al comité la propuesta de exigir una evidencia por hito. Medir la cobertura por etapa y los reintentos en centros con conectividad irregular.

**Repregunta de gobierno.** En la primera consulta de AWS, cuatro expedientes tenían acta y ninguno mostraba el cierre en el informe. ¿El indicador de conciliación es 0 % o 100 %? La concordancia fue 0 de 4 y la discrepancia 4 de 4 en ese conjunto. Propón qué medirías al repetir la consulta y quién aprobaría el resultado. Ver [ficha 08](08_Pruebas_y_brechas.md).

**Orden de estudio.** Usar el glosario para desarrollar las siglas, la guía de defensa para identificar objetivo y riesgo y el banco por unidades para practicar una pregunta de cada bloque. La semana 16 reúne hoja de ruta, responsables y medición. En el expediente de esa semana D1 identifica el cronograma y D2 el proceso de gobierno. Citar siempre la entrega junto al número de diagrama.
