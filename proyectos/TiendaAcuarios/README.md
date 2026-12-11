# TiendaAcuarios · caso práctico

Caso práctico con el que el equipo probó por primera vez el flujo de trabajo con IA. El proyecto piloto ([`jjlizcano/tienda-acuarios`](https://github.com/jjlizcano/tienda-acuarios)) llegó a su **cierre técnico**: este archivo conserva el contexto, lo que quedó implementado, las lecciones de la primera prueba y el plan que se ejecutó. Las reglas generales están, en versión genérica, en el [README](../../README.md), en la [guía del stack](../../docs/GUIA-STACK.md) y en la [plantilla `AGENTS-TEMPLATE.md`](../../AGENTS-TEMPLATE.md).

## El proyecto

- **Qué era:** una tienda online de acuarios con carrito y pedido por WhatsApp, más un panel de administración.
- **Stack:** Python 3.13 con uv, FastAPI, SQLite con migraciones de Alembic, Pillow para las fotos, pytest, frontend estático en `static/` (HTML + JS sin build + Tailwind por CDN).
- **Arquitectura:** monolito.

  ```
  app/                 # FastAPI: main.py, models.py, schemas.py, database.py, config.py
  alembic/versions/    # migraciones del esquema
  static/              # index.html, admin.html, css/*.css, js/*.js
  tests/
  .github/workflows/   # ci.yml
  ```

- **Herramientas:** Git/GitHub CLI, Orca con un worktree por feature (p. ej. `feat/carrito-whatsapp`) y Claude Code como agente.
- **Convenciones de datos:** precios en COP como enteros, calculados en el servidor.

## Funcionalidades cerradas

El detalle de cada requerimiento, con sus criterios de aceptación y tests, está en [`docs/REQUERIMIENTOS.md`](https://github.com/jjlizcano/tienda-acuarios/blob/main/docs/REQUERIMIENTOS.md) del proyecto. La última funcionalidad cerrada es la galería de **múltiples fotos por producto**:

- **Datos:** la migración `0005_producto_imagenes` crea la tabla `producto_imagenes` y copia en ella las fotos propias que ya existían. Cada producto admite hasta 10 imágenes y la primera es la principal.
- **Tarjetas del catálogo:** muestran la foto principal. Al pasar el cursor, la tarjeta se amplía ligeramente y gana sombra (solo en dispositivos con ratón).
- **Detalle:** galería cíclica con flechas, indicador de posición y navegación con el teclado.
- **Administración (`/admin`):** agregar y eliminar fotos, y reordenarlas arrastrándolas o con los botones "Mover antes" y "Mover después", también en la vista previa al crear un producto.

## Integración continua y calidad

- **Workflow:** [`.github/workflows/ci.yml`](https://github.com/jjlizcano/tienda-acuarios/blob/main/.github/workflows/ci.yml) ejecuta `uv sync --locked` y `uv run pytest` en cada PR hacia `main` y en cada push a `main` ([guía del stack §6](../../docs/GUIA-STACK.md#6-integración-continua-github-actions)).
- **Tests:** la suite cerró con 141 tests en verde.
- **`httpx2` en el grupo `dev`:** evita el `DeprecationWarning` de `starlette.testclient` ([guía del stack §1](../../docs/GUIA-STACK.md#1-python-con-uv-nunca-con-pip-global)).
- **`main` protegida:** un Branch Ruleset obliga a pasar por un PR con el check `Tests` en verde ([fase 3.1 del plan de instalación](../../docs/PLAN-INSTALACION-EQUIPO.md#31-proteger-main-con-un-branch-ruleset)).

## Lecciones aprendidas

| Qué pasó | Qué aprendimos | Dónde quedó la regla |
|---|---|---|
| `uv init` generó un paquete en `src/` que la app no usaba. Al borrarlo, `uv` falló porque seguía intentando construirlo. Se arregló quitando `[build-system]` y `[project.scripts]` y añadiendo `[tool.uv] package = false` | Las apps se crean con `uv init --app --no-package` | [Guía del stack §1](../../docs/GUIA-STACK.md#1-python-con-uv-nunca-con-pip-global) |
| Se subió un número de teléfono real en `.env.example` y luego se reemplazó, pero **sigue en el historial de Git** | Ningún dato real en archivos versionados; un commit nuevo no borra el historial | [Guía del stack §2](../../docs/GUIA-STACK.md#2-secretos) y [plantilla](../../AGENTS-TEMPLATE.md) |
| Abrir `wa.me` después de un `fetch` lo bloqueaba el navegador | La pestaña se abre en el mismo clic, antes del `fetch` | [Guía del stack §5](../../docs/GUIA-STACK.md#5-problemas-conocidos) |
| `curl` desde Git Bash con tildes en el cuerpo fallaba con "error parsing the body"; la consola mostraba `P�rez` | Probar la API con tests, `/docs` o Bruno; verificar datos con `ascii(...)` | [Guía del stack §5](../../docs/GUIA-STACK.md#5-problemas-conocidos) |
| Los worktrees nuevos de Orca arrancaban sin `.env`, sin `.venv` y sin la BD SQLite | Preparar cada worktree al crearlo | [README, Flujo 2 §2.2](../../README.md#22-reglas-críticas-de-los-worktrees) |
| `gh pr merge --delete-branch` no borraba la rama local mientras su worktree existía | Cerrar el worktree al terminar la tarea | [README, Flujo 2 §2.6](../../README.md#26-cierra-el-worktree) |

## Flujo de trabajo vigente

Desde la segunda fase de trabajo, `tienda-acuarios` aplica dos reglas nuevas de la [plantilla](../../AGENTS-TEMPLATE.md), que se copian a su `AGENTS.md`:

- **Cero auto-atribución.** Solo figuran autores humanos en commits, PRs, `pyproject.toml`, `README.md` y encabezados de archivo. Ningún agente se añade como autor ni con `Co-Authored-By`.
- **Requerimientos primero.** El repo mantiene `docs/REQUERIMIENTOS.md` ([formato](../../docs/REQUERIMIENTOS-EJEMPLO.md)). Cada funcionalidad se registra como `[ ]` con criterios de aceptación verificables antes de escribir código y se marca `[x]` en el PR que la implementa, con la suite en verde.

## Plan ejecutado

Las cinco fases planificadas están fusionadas en `main`.

| Fase | Rama y PR | Qué se hizo | Decisión tomada |
|---|---|---|---|
| 0 · Preparar el repo | `docs/requerimientos` ([#3](https://github.com/jjlizcano/tienda-acuarios/pull/3)) | Se copiaron las reglas nuevas al `AGENTS.md` del proyecto y se revisó la auto-atribución | — |
| 1 · Inventario | `docs/requerimientos` ([#3](https://github.com/jjlizcano/tienda-acuarios/pull/3)) | Se creó `docs/REQUERIMIENTOS.md` con lo ya implementado, cruzando cada criterio con su test o verificación | — |
| 2 · Migraciones | `chore/alembic` ([#4](https://github.com/jjlizcano/tienda-acuarios/pull/4)) | Se introdujo Alembic con una migración base que respeta las BD SQLite existentes sin perder datos | Alembic, en local y en producción |
| 3 · RF-10 Eliminar productos | `feat/eliminar-producto` ([#5](https://github.com/jjlizcano/tienda-acuarios/pull/5)) | Borrado lógico: columna `activo` (migración con valor por defecto `true` para los productos existentes). `DELETE /api/productos/{id}` lo desactiva y existe una forma de reactivarlo. El catálogo público oculta los inactivos; el admin los ve. Botón con confirmación en `/admin`. Los pedidos con ese producto conservan su historial | Borrado lógico (`activo`), no físico: `pedido_items` apunta a `productos` con FK |
| 4 · RF-11 Categorías dinámicas | `feat/categorias` ([#6](https://github.com/jjlizcano/tienda-acuarios/pull/6)) | Tabla `categorias` con CRUD en `/admin`: crear, renombrar y eliminar solo si no tiene productos (409 si los tiene). Migración que crea la tabla, siembra las categorías actuales más las nuevas y enlaza los productos existentes. La validación de `categoria` pasa de la lista fija de `config.py` a la BD | Tabla en BD, no lista fija |

Decisiones de la fase 4:

- **Semilla de categorías:** las cinco actuales (Iluminación, Filtros, Sustratos, Acondicionadores, Accesorios) más Alimentos, Peces, Plantas naturales, Urnas y Acuarios, Calefacción y Aireación, y Medicamentos y Tests. Después se ajustan desde `/admin`.
- **Productos inactivos:** también impiden eliminar su categoría (`409 Conflict`), para mantener íntegra la llave foránea y poder reactivarlos sin problemas.
