<!--
PLANTILLA de docs/REQUERIMIENTOS.md para cada repositorio.

Cómo usarla:
  1. Copia este archivo al repo como docs/REQUERIMIENTOS.md.
  2. En un repo existente, inventaría primero lo ya implementado (marcado [x]) y cruza cada
     criterio con su test. Si un criterio no tiene test, déjalo [ ] hasta cubrirlo.
  3. Sustituye los ejemplos por los requerimientos reales y borra este comentario.

Reglas (resumen de AGENTS-TEMPLATE.md, sección "Requerimientos"):
  - Todo requerimiento nuevo se registra como [ ] con criterios verificables ANTES de escribir código.
  - Un ajuste a algo que ya existe no es un RF nuevo: se añaden o corrigen criterios en su RF,
    tachando lo reemplazado. Si el RF estaba en [x], su encabezado baja temporalmente a [ ] y el
    criterio nuevo o corregido lleva (pendiente). Al verificarlo con su test y la suite en verde,
    se quita (pendiente); el RF vuelve a [x] cuando no quede ninguno.
  - Un error o una errata no cambian el requerimiento.
  - Se marca [x] solo cuando todos sus criterios tienen test o verificación y la suite está en verde,
    en el mismo PR que lo implementa.
  - No se borran: los descartados se tachan con el motivo.
  - Los IDs (RF-<n>) son correlativos y no se reutilizan.
-->

# Requerimientos · <NOMBRE_PROYECTO>

Estado: `[x]` implementado y verificado · `[ ]` pendiente o en curso · `~~tachado~~` descartado.

Un criterio de aceptación (CA) es **verificable** si se puede comprobar con un test o con un paso concreto (petición, clic, comando) y un resultado esperado. "Funciona bien" o "es rápido" no son criterios.

## Implementados

- [x] **RF-1 · Listar el catálogo**
  - CA1: `GET /api/productos` devuelve 200 con la lista ordenada por categoría y nombre. *(test: `test_listar_productos`)*
  - CA2: `GET /api/productos?categoria=X` devuelve solo productos de la categoría X.

## Pendientes

- [ ] **RF-2 · Crear producto (admin)** — estaba en `[x]`; reabierto por un ajuste.
  - CA1: `POST /api/productos` con datos válidos y token de admin → 201 con el producto creado.
  - CA2: ~~un nombre ya existente → 409.~~ un nombre ya existente, sin distinguir mayúsculas, → 409. *(pendiente)*
  - CA3: precio ≤ 0 o stock < 0 → 422.
  - CA4: un nombre vacío → 422. *(pendiente)*

- [ ] **RF-3 · Eliminar producto (admin)**
  - CA1: `DELETE /api/productos/{id}` sin token válido → 401.
  - CA2: `DELETE /api/productos/{id}` con un id inexistente → 404.
  - CA3: tras eliminarlo, el producto deja de aparecer en `GET /api/productos`.
  - CA4: los pedidos que lo incluían conservan su línea con nombre y precio originales.

## Descartados

- ~~**RF-4 · Pago con tarjeta en la tienda**~~ — descartado: los pedidos se cierran por WhatsApp.
