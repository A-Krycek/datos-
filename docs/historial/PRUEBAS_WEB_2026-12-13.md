# EcoRAEE Cloud · Pruebas funcionales de la web

**13 de diciembre de 2026 · Revisión da02b48 · Grupo 8**

**Recomendación de QA.** Posponer los cierres con equipos reales hasta resolver WEB-01 y WEB-02. Al volver desde otra pantalla, el taller y el formulario de destino pueden guardar información en un expediente distinto. Los dos fallos tienen una causa común y se cuentan por separado por afectar operaciones diferentes.

Se probaron las diez vistas de la versión modular en Chrome con Playwright, en escritorio de 1440 × 925 y con ventana móvil de 390 × 844. Se usaron cinco perfiles de prueba, cuatro servicios FastAPI y PostgreSQL en Docker Compose aislado. Se observaron formularios, respuestas HTTP, comportamiento al recargar y registros en base de datos. Las pruebas usaron datos sintéticos. La evaluación móvil corresponde a una ventana de Chrome. Quedan fuera AWS, teléfonos físicos, otros navegadores y pruebas de carga.

## Evidencia principal

1. En taller, un técnico seleccionó QR-UIDA-PC-001 y escribió un diagnóstico específico. Tras ir al catálogo y volver, la selección pasó a QA-RED. Al guardar, la API creó la evaluación 7 en QA-RED. El equipo original todavía no tenía dictamen en ese momento.
2. Con dos dispositivos aptos para donación, se preparó ACTA-PC-001 para QR-UIDA-PC-001. Tras el mismo cambio de vista, la web cerró QA-RED con ese certificado. PostgreSQL mostró la secuencia 6 de QA-RED en estado 7 y el equipo original sin destino. En una segunda reproducción, las capturas 19 y 20 muestran el cambio de selección a QA-RECEPTOR antes de enviar. Esa segunda acta quedó sin enviar.
3. En la revisión probada, navigateTo vuelve a ejecutar renderTechnicalView y renderFinalDestinationView. Ambas funciones vacían las opciones y las reconstruyen, dejando otros valores del formulario intactos. Revisar app.js en las líneas 340, 1296 y 1712. La prueba de aceptación debe comprobar los dos expedientes después de recargar, incluida la ausencia de cambios en el equipo ajeno.

## Registro de hallazgos

La prioridad refleja el impacto observado. Crítica identifica una operación guardada en otro expediente. Alta cubre pérdidas, privacidad y datos esenciales incorrectos. Media cubre inconsistencias y obstáculos de uso. Baja cubre mensajes o navegación con otra vía disponible. Las propuestas son criterios para la siguiente intervención. El código de aplicación se mantuvo intacto.

### Crítica · 2

| ID | Pantalla o campo | Cómo reproducir | Resultado observado | Criterio para corregir y volver a probar |
| --- | --- | --- | --- | --- |
| WEB-01 | Destino final | Preparar ACTA-PC-001 para QR-UIDA-PC-001, ir al catálogo, volver y guardar. | La selección cambió a QA-RED, conservó receptor, fecha, acta y notas y cerró QA-RED (200). El equipo original quedó abierto. | Vincular el borrador al QR original. Al volver, conservar la selección o impedir el envío. Confirmar el QR y el receptor antes del cierre. |
| WEB-02 | Taller | Elegir un QR distinto del primero y escribir el diagnóstico. Ir al catálogo, regresar y guardar. | El dictamen de PC-001 se insertó en QA-RED (201). El selector cambió sin limpiar el texto. | Restaurar el QR y sus campos como una unidad. Conservar el borrador separado por equipo y usuario. |

### Alta · 10

| ID | Pantalla o campo | Cómo reproducir | Resultado observado | Criterio para corregir y volver a probar |
| --- | --- | --- | --- | --- |
| WEB-03 | Contraseña | Escribir una clave actual ficticia y repetir una nueva válida. | La pantalla confirmó el cambio sin petición. La nueva recibió 401 y la anterior 200. | Comprobar la contraseña actual en el servidor y confirmar únicamente después de guardar. Ocultar la acción hasta implementarla. |
| WEB-04 | Sesión compartida | Completar un borrador de alta con una foto, cancelar, cambiar de auditor a administrador y abrir el alta. | El segundo usuario pudo leer QR, observaciones y el archivo de la sesión anterior. | Al cambiar o cerrar la sesión, vaciar formularios, ficheros y vistas previas. Añadir salida explícita. |
| WEB-05 | Evidencia | Seleccionar un PNG ilegible de 18 bytes, guardar, evaluar y certificar. | El equipo se creó, el archivo se aceptó (200), la galería mostró una imagen rota y la donación se cerró con esa única evidencia. | Validar que la foto pueda decodificarse antes del alta y en evidencias. Exigir al cierre una foto válida y recuperable. |
| WEB-06 | Edición simultánea | Abrir QA-RED en dos sesiones con 2,45 kg. A guarda 4,36. B cambia solo la observación y guarda. | El peso volvió a 2,45 kg sin aviso. La observación de B se conservó. | Enviar solo los cambios y validar una versión del registro. Avisar del conflicto antes de sobrescribir. |
| WEB-07 | Evaluación repetida | Hacer doble clic al guardar el dictamen de QA-RED. | Dos respuestas 201. PostgreSQL registró dos evaluaciones y las secuencias 3 y 4 del historial con el mismo texto. | Deshabilitar Guardar mientras se espera y reconocer reintentos de la misma operación en la API. |
| WEB-08 | Piezas recuperadas | Registrar Memoria de prueba 8GB y Operativa en el taller y guardar. | El formulario se vació y confirmó éxito. La solicitud omitió ambos campos. | Guardar las piezas vinculadas al dictamen y recuperarlas al consultar. Mientras tanto, retirar la promesa de ingreso a stock. |
| WEB-09 | Diagnóstico y donación | Elegir No enciende, clasificación reutilizable, aprobar donación y dejar solo espacios en el diagnóstico funcional. | Se guardó NO_POWER · y se certificó la donación de QA-UNO. | Separar arranque y diagnóstico. Exigir contenido real y nueva comprobación de funcionamiento para donar. |
| WEB-10 | Datos del fabricante | Omitir serie, especificaciones y observaciones al dar de alta QA-RED. | Se generó SN-QA-RED como serie de fábrica. Una observación afirmó almacenamiento S3 en la instalación local. El formulario también rellena las especificaciones. | Distinguir el identificador interno de una serie verificada. Conservar campos desconocidos vacíos y registrar el almacenamiento real. |
| WEB-11 | Lote sin código | Pegar tres espacios en el código de lote y guardar con los demás campos válidos. | Se guardó un código vacío en PostgreSQL (201). | Validar longitud después de recortar en la web, la API y la base. |
| WEB-12 | Movimiento de estado | Enviar solo espacios como motivo de recolección de QA-UNO. | El cambio persistió con observación vacía (200). La repetición con motivo recibió 409. | Validar el motivo antes de cambiar de estado y conservar una opción auditada para corregir omisiones. |

### Media · 13

| ID | Pantalla o campo | Cómo reproducir | Resultado observado | Criterio para corregir y volver a probar |
| --- | --- | --- | --- | --- |
| WEB-13 | Perfil | Introducir datos válidos, guardar y recargar. Repetir con nombre de espacios y teléfono abc. | Confirmó éxito sin guardar los datos. Aceptó también los valores inconsistentes. | Persistir el perfil en el servidor y comprobar que los datos vuelvan tras iniciar sesión. Validar teléfono y campos en blanco. |
| WEB-14 | Lote y centro | En un lote del Sur pulsar Agregar Ítem. | El formulario abrió sin lote y con el centro Norte. Permitió asignar el lote del Sur desde el Norte sin aviso. | Preseleccionar lote y centro. Acordar cuándo puede variar el centro y exigir justificación si procede. |
| WEB-15 | Consulta de lote | Pulsar Ver 2 Equipos en LOTE-FICHA-81. | El catálogo mostró 0 de 6. El buscador trata el código como texto y omite el campo lote. | Filtrar por identificador de lote y mostrar un filtro que se pueda quitar. |
| WEB-16 | Conciliación del lote | Recibir dos equipos de 2,45 kg en un lote de una unidad y 1,5 kg. | La tarjeta mostró 2 de 1 y 4,9 kg con avance del 100 % sin destacar el exceso. | Mostrar diferencia de unidades y peso. Confirmar con el docente si hay que impedir la recepción o permitir conciliación. |
| WEB-17 | Peso de edición | Comparar alta de 300,01 kg con edición de 301 kg. | Alta bloqueada y edición aceptada (200). | Definir el límite común y exigirlo en alta y edición tanto en navegador como en API. |
| WEB-18 | Borrador de alta | Cancelar un alta con datos, centro 2, lote y foto. Abrir Registrar otra vez. | Se conservaron QR, serie y archivo, pero se perdió el lote y cambió el centro a 1. | Ofrecer descartar o continuar con todos los datos del mismo usuario. |
| WEB-19 | Carga interrumpida | Interrumpir la petición de fotografía tras crear el equipo. Cancelar y abrir el alta. | El formulario seguía bloqueado en QA-RED. La recarga de la foto funcionó sin duplicar el equipo. | Ofrecer Reanudar foto y Nuevo equipo por separado. Marcar los registros incompletos. |
| WEB-20 | Observaciones de cierre | Escribir espacios en el campo marcado obligatorio y cerrar. | El servidor guardó una cadena vacía y cerró el equipo. | Alinear la obligatoriedad entre pantalla y servidor. Si es obligatorio, rechazar texto vacío. |
| WEB-21 | Categoría de catálogo | Crear Consolas de prueba y revisar el filtro. | La categoría libre se guarda pero el filtro contiene una lista fija que la omite. | Usar el mismo catálogo en registro y búsqueda, con una opción para las categorías nuevas. |
| WEB-22 | Permisos y estados | Como técnico abrir el alta e intentar guardarla. Como administrador intentar editar y dar de baja un equipo cerrado. | Se permite llenar datos para rechazarlos al final. El técnico también ve el botón de cierre activo si hay candidatos. | Indicar el rol o estado requerido antes de rellenar campos. Mantener las comprobaciones del servidor. |
| WEB-23 | Uso móvil | En 390 × 844 entrar al catálogo y abrir el alta. | El contenido comienza cerca de 992 px, bajo el menú. Un aviso llega a tapar el botón Guardar y en escritorio interceptó un clic. | Usar navegación plegable, mostrar la vista seleccionada y reservar espacio para avisos. |
| WEB-24 | Teclado | Abrir el alta, pulsar Tab y luego Escape. | El foco pasa al buscador detrás del diálogo. Escape no lo cierra. | Llevar el foco al primer campo, mantenerlo dentro, devolverlo al botón y ofrecer cancelar con Escape. |
| WEB-25 | Demostración académica | Probar CP-04, CP-14 y los accesos directos LP-011 y MO-007 sobre los datos iniciales. | CP-04 no abrió la baja. CP-14 mostró REGISTRADO pese a anunciar cierre. Los dos QR rápidos no existían. | Preparar casos coherentes con la base de demostración o tomar ejemplos del inventario real. |

### Baja · 5

| ID | Pantalla o campo | Cómo reproducir | Resultado observado | Criterio para corregir y volver a probar |
| --- | --- | --- | --- | --- |
| WEB-26 | QR y longitud de campos | Usar QR con espacios, QR de 51 caracteres, categoría de 101 o modelo de 161. | La API devuelve 422 con mensajes en inglés, incluso una expresión regular sin explicación. | Mostrar el límite junto al campo, en español, con un QR válido de ejemplo. |
| WEB-27 | Texto en selectores | Guardar Teclado & Módulo Ñ y consultar taller y destino. | Aparece Teclado &amp; Módulo Ñ en ambos selectores. | Asignar el valor original mediante textContent sin convertirlo previamente a entidades. |
| WEB-28 | Búsqueda rápida | Teclear qa-red y pulsar Enter en trazabilidad. | Enter no buscó. Al pulsar Rastrear se abrió el equipo. | Admitir Enter para teclado y lectores de QR. Añadir una etiqueta visible permanente. |
| WEB-29 | Interfaz de evaluación | Elegir clase 3 y marcar donación. | La casilla se puede activar. La API rechaza la combinación con 400. | Habilitar la casilla solo para clase 1 y explicar la restricción. |
| WEB-30 | Disponibilidad | Interrumpir una consulta del grafo manteniendo autenticación en línea. | El grafo mostró N/D mientras la cabecera indicaba Servidor Conectado. | Indicar qué servicio responde y qué módulo se encuentra temporalmente fuera de línea. |

## Controles que funcionaron

| Área | Resultado observado |
|---|---|
| Acceso | Se exigieron usuario y contraseña. La clave incorrecta fue rechazada. Solo el técnico tuvo habilitado el botón de evaluación entre los cinco perfiles. |
| Alta | Se hizo obligatorio adjuntar foto, modelo, categoría, QR y peso. El QR se convirtió a mayúsculas y los duplicados se rechazaron, incluido el de un equipo dado de baja. Se conservaron tildes y el contenido escrito en especificaciones. |
| Límites | Se admitieron 0,05 y 300 kg. Se rechazaron peso vacío, −1, 0, 0,04, 0,055 y 300,01. En lotes se admitieron 1 y 500 unidades y se rechazaron 0, 1,5 y 501. El peso declarado admitió 0,5 y rechazó 0,4 y 0,55. |
| Fotografías | La vista previa mostró el PNG de control. Se bloquearon un archivo vacío, texto declarado como texto y un archivo de 5 MiB más un byte. Una segunda foto se recuperó en la galería. Un reintento tras fallo de red solo repitió la carga. |
| Inventario | Funcionaron búsquedas por QR, serie, modelo y procesador, y filtros por estado y centro. La edición conservó el cambio de condición y permitió vaciar serie, especificaciones y notas. |
| Trazabilidad | Se pudo buscar por serie y por QR en minúsculas. El servidor rechazó repetir la transición y rechazó con 409 la edición y baja después del cierre. Para una baja normal exigió justificación y conservó la fila inactiva. |
| Traslado | Se rechazaron el envío vacío, origen igual a destino y transportista de espacios. En tránsito el equipo salió de los candidatos a cierre. Al confirmar la entrega cambió del Norte al Sur. |
| Destino | Se rechazaron fechas anteriores al alta y futuras, entidad y certificado en blanco y canales incompatibles. Hubo cierres de donación y reciclaje recuperables en otra sesión. |
| Red y accesibilidad | Flujo y corte coincidieron en 3100 y 2000 kg por semana. Tras un corte simulado de red apareció N/D y después se recuperó el cálculo. Se activó el contraste y la fuente del cuerpo pasó de 14 a 17 px. |

## Decisiones y límites de interpretación

- El mismo número F-01 quedó asociado a dos equipos. Confirmar si un acta puede cubrir varios equipos antes de imponer unicidad.
- El exceso sobre lo declarado en el lote requiere una política de conciliación. El hallazgo es la falta de aviso. El peso declarado y el medido pueden diferir.
- El permiso del auditor para cerrar expedientes debe contrastarse con la política del equipo. Se comprobó la interfaz de los cinco perfiles, sin agotar todas las combinaciones de autorización.
- Los avisos de éxito del perfil y la contraseña se generaron en el navegador. La prueba del cambio de clave se realizó exclusivamente sobre una cuenta ficticia de laboratorio.
- El paquete local de evidencias contiene la matriz filtrable, capturas seleccionadas, resultados de la interfaz y consultas SQL. Una fila por foto hace que QA-RED aparezca dos veces en la primera consulta. Corresponde al mismo cierre.
