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

## Pendientes

- [ ] **RF-1 · Crear tareas**
  - CA1: POST /api/tasks con datos válidos devuelve 201.
  - CA2: Cada tarea tiene un identificador único.
  - CA3: El título es obligatorio.
  - CA4: La prioridad puede ser baja, media o alta.
  - CA5: Los datos inválidos devuelven 422.
  - CA6: El estado inicial es pendiente.

- [ ] **RF-2 · Listar tareas**
  - CA1: GET /api/tasks devuelve 200.
  - CA2: Devuelve todas las tareas registradas.
  - CA3: Si no existen tareas, devuelve una lista vacía.

- [ ] **RF-3 · Actualizar estado de una tarea**
  - CA1: PATCH /api/tasks/{id} permite cambiar el estado.
  - CA2: Estados válidos: pendiente, en progreso y completada.
  - CA3: Un identificador inexistente devuelve 404.
  - CA4: Un estado inválido devuelve 422.

- [ ] **RF-4 · Eliminar tareas**
  - CA1: DELETE /api/tasks/{id} devuelve 204.
  - CA2: Un identificador inexistente devuelve 404.
  - CA3: La tarea eliminada desaparece del listado.

- [ ] **RF-5 · Interfaz web**
  - CA1: La aplicación muestra las tareas registradas.
  - CA2: Permite crear tareas.
  - CA3: Permite actualizar el estado de las tareas.
  - CA4: Permite eliminar tareas.
  - CA5: Muestra mensajes cuando ocurre un error.

## Descartados

Ninguno por el momento.
