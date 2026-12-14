# Requerimientos · Gestor de tareas

Estado:
- [x] Implementado y verificado.
- [ ] Pendiente o en curso.
- ~~Tachado~~ Descartado.

## Objetivo

Desarrollar una aplicación web que permita
gestionar tareas de proyectos.

## Implementados

- [x] **RF-6 · Verificar la disponibilidad de la aplicación**
  - CA1: GET /health devuelve HTTP 200.
  - CA2: La respuesta contiene el JSON {"status": "ok"}.
  - CA3: POST /health devuelve HTTP 405.
  - CA4: Una prueba automatizada verifica la respuesta correcta.
  - CA5: Una prueba automatizada verifica el método no permitido.

- [x] **RF-1 · Crear tareas**
  - CA1: POST /api/tasks con datos válidos devuelve 201.
  - CA2: Cada tarea tiene un identificador único.
  - CA3: El título es obligatorio.
  - CA4: La prioridad puede ser baja, media o alta.
  - CA5: Los datos inválidos devuelven 422.
  - CA6: El estado inicial es pendiente.
  - CA7: La descripción es opcional y su valor predeterminado es una cadena vacía.
  - CA8: Si se omite la prioridad, se asigna media.
  - CA9: El título se guarda sin espacios exteriores y no puede quedar vacío.
  - CA10: El identificador es un UUID v4 generado por el servidor.
  - CA11: La petición solo admite title, description y priority. Cualquier otro campo devuelve 422.
  - CA12: La respuesta 201 contiene la tarea completa con id, title, description, priority y status.
  - CA13: Una petición válida almacena la tarea en memoria. Una petición inválida no modifica los datos almacenados.

- [x] **RF-2 · Listar tareas**
  - CA1: GET /api/tasks devuelve 200.
  - CA2: Devuelve todas las tareas registradas.
  - CA3: Si no existen tareas, devuelve una lista vacía.

- [x] **RF-3 · Actualizar estado de una tarea**
  - CA1: PATCH /api/tasks/{id} permite cambiar el estado.
  - CA2: Estados válidos: pendiente, en progreso y completada.
  - CA3: Un identificador inexistente devuelve 404.
  - CA4: Un estado inválido devuelve 422.
  - CA5: Una actualización válida devuelve HTTP 200 y la tarea completa actualizada.
  - CA6: La petición admite exclusivamente el campo obligatorio `status`. Los campos adicionales, ausentes o nulos devuelven 422.
  - CA7: Un identificador con formato UUID inválido devuelve 422.
  - CA8: La actualización conserva `id`, `title`, `description` y `priority`.
  - CA9: Cualquier transición entre estados permitidos es válida, incluida la repetición del estado actual.
  - CA10: Una petición inválida no modifica ninguna tarea almacenada.
  - CA11: Las entradas inválidas que puedan causar errores de serialización devuelven 422 con una respuesta JSON válida.

- [x] **RF-4 · Eliminar tareas**
  - CA1: DELETE /api/tasks/{id} devuelve 204.
  - CA2: Un identificador inexistente devuelve 404.
  - CA3: La tarea eliminada desaparece del listado.
  - CA4: Una eliminación satisfactoria devuelve un cuerpo vacío.
  - CA5: Un identificador con formato UUID inválido devuelve 422.
  - CA6: La eliminación conserva intactas las demás tareas.
  - CA7: Una eliminación fallida no modifica las tareas almacenadas.

  La prueba `test_deleted_task_disappears_from_list` de `tests/test_delete_tasks.py`
  verifica CA3 con RF-2 y RF-3. Tras eliminar B, el listado conserva todos los
  atributos de A y C, incluido el estado actualizado de A. Al eliminar ambas,
  `GET /api/tasks` devuelve 200 y `[]`.

- [x] **RF-5 · Interfaz web**
  - CA1: La aplicación muestra las tareas registradas.
  - CA2: Permite crear tareas.
  - CA3: Permite actualizar el estado de las tareas.
  - CA4: Permite eliminar tareas.
  - CA5: Muestra mensajes cuando ocurre un error.
  - CA6: GET / devuelve HTTP 200 con la interfaz HTML y sus recursos CSS y JavaScript están disponibles.
  - CA7: Al abrir la interfaz se consulta GET /api/tasks mediante Fetch API y se muestran el título, descripción, prioridad y estado de cada tarea.
  - CA8: Si la API devuelve una lista vacía, se muestra un mensaje indicando que todavía no hay tareas.
  - CA9: El formulario permite introducir título, descripción opcional y prioridad, con prioridad media predeterminada.
  - CA10: El formulario impide enviar títulos vacíos o compuestos exclusivamente por espacios y muestra un mensaje de validación.
  - CA11: Una creación satisfactoria incorpora la tarea devuelta por la API y restablece el formulario sin recargar la página.
  - CA12: Cada tarea permite seleccionar pendiente, en progreso o completada. Una actualización satisfactoria refleja el estado devuelto por la API.
  - CA13: La eliminación requiere confirmación. Cancelarla conserva la tarea y confirmarla la retira después de recibir HTTP 204.
  - CA14: Las operaciones muestran indicadores de carga y evitan solicitudes duplicadas mientras están en curso.
  - CA15: Los errores de validación, recurso inexistente, servidor y conexión muestran mensajes comprensibles en español.
    - Se distingue la desconexión del tiempo de espera agotado y se borra el éxito anterior al iniciar otra operación o validación.
  - CA16: Una creación fallida conserva los datos del formulario y una actualización fallida recupera el último estado confirmado, salvo que la tarea ya no exista.
    - Tras una creación incierta, actualizar el listado conserva el formulario y el aviso. Repetir los mismos datos requiere confirmación. Cancelar no envía POST y aceptar envía uno, sin reintentos automáticos.
  - CA17: Los títulos y descripciones se representan como texto, sin interpretar HTML ni ejecutar contenido introducido por el usuario.
  - CA18: La interfaz permite realizar todas las operaciones mediante teclado y presenta campos etiquetados y mensajes accesibles.
    - Tras un PATCH 422 con textos largos a 320 y 375 px, el selector enfocado sigue visible, el error se anuncia y se puede continuar con Tab.
  - CA19: La interfaz permite gestionar tareas desde una anchura de 320 px sin desplazamiento horizontal de la página.
  - CA20: La interfaz utiliza exclusivamente los cuatro endpoints de tareas existentes mediante Fetch API desde el mismo origen.
  - CA21: La incorporación de la interfaz conserva los contratos de RF-1, RF-2, RF-3, RF-4 y RF-6 y mantiene aprobadas las 78 pruebas existentes junto con las nuevas pruebas.

## Pendientes

Ninguno por el momento.

## Descartados

Ninguno por el momento.
