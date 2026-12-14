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

## Pendientes

- [ ] **RF-5 · Interfaz web**
  - CA1: La aplicación muestra las tareas registradas.
  - CA2: Permite crear tareas.
  - CA3: Permite actualizar el estado de las tareas.
  - CA4: Permite eliminar tareas.
  - CA5: Muestra mensajes cuando ocurre un error.

## Descartados

Ninguno por el momento.
