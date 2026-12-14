# AGENTS.md · Gestor de tareas

Guía para los agentes de IA (Claude Code, Codex, OpenCode, GitHub Copilot u otros) que trabajan en este repositorio.

## Proyecto

- **Qué es:** Aplicación web para crear, consultar, actualizar y eliminar tareas de proyectos.
- **Stack:** Python 3.13 + uv, FastAPI, pytest, HTML, CSS, JavaScript.
- **Idioma:** Español para los textos de usuario e inglés para los nombres en el código.

## Reglas obligatorias

Estas reglas no son sugerencias. Si una tarea parece exigir romper alguna, detente y pregunta.

### Dependencias

<!-- Si el stack es Python, el estándar de la empresa es uv (deja este bloque). Si no, sustitúyelo por el gestor del stack (npm, cargo, etc.). -->

- **Usa siempre `uv`.** Nunca `pip install`, `python -m pip`, `poetry` ni `conda`, y nunca instales nada en el Python global.
- **Añade dependencias con `uv add <pkg>`** (dev/tests: `uv add --dev <pkg>`) y quítalas con `uv remove <pkg>`. No edites a mano las listas de dependencias de `pyproject.toml`.
- **El cliente de los tests es `httpx2`,** no `httpx`: `uv add --dev pytest httpx2`. Con `httpx`, `TestClient` emite un `DeprecationWarning` en cada ejecución.
- **Ejecuta todo con `uv run <cmd>`.** No actives el `.venv` ni llames a `python` o `pytest` directamente.
- **`uv.lock` se commitea siempre;** `.venv/` nunca.
- **No cambies la versión de Python** (`.python-version`) sin que te lo pidan.

### Estructura de carpetas

- **El código de la app vive en `app/`.** Los tests viven en `tests/`.
- **No crees carpetas de primer nivel nuevas** (`src/`, `lib/`, `utils/`…) sin autorización.
- **Monolito:** el frontend es estático en `static/`, sin paso de build.
- La documentación vive en `docs/`.

### Secretos y `.env`

- **Nunca leas, muestres ni commitees `.env`.** `.env`, las bases de datos locales y los entornos virtuales deben estar en `.gitignore`.
- **Toda variable de entorno nueva** se documenta en el mismo cambio, en `.env.example` (con un **valor ficticio**) y en la sección "Variables de entorno" de abajo.
- **Ningún dato real en archivos versionados,** tampoco en `.env.example`, los tests ni los seeds: nada de teléfonos, correos, tokens, claves ni URLs internas. Usa placeholders como `cambia_esto`.
- **Si encuentras un secreto ya versionado,** avisa. No lo "arregles" en silencio: el historial de Git lo sigue conteniendo.

### Requerimientos

- **El repo mantiene `docs/REQUERIMIENTOS.md`** con los requerimientos implementados (`[x]`) y los pendientes (`[ ]`).
- **Antes de escribir código** para una funcionalidad nueva, regístrala como `[ ]` con un ID (`RF-<n>`) y sus criterios de aceptación verificables (comprobables con un test o un paso concreto). Si el requerimiento no está o es ambiguo, propón el texto y espera la aprobación.
- **No todo cambio es un RF nuevo:**
  - **Funcionalidad nueva:** RF nuevo.
  - **Ajuste a algo que ya existe** (texto, diseño, comportamiento): añade o corrige criterios en el RF existente y tacha (`~~…~~`) lo reemplazado. Si añades o corriges un criterio en un RF marcado `[x]`, el encabezado del RF baja temporalmente a `[ ]` y ese criterio lleva `(pendiente)`. Cuando tenga test o verificación y la suite esté en verde, quita `(pendiente)`; el RF vuelve a `[x]` cuando no quede ninguno. También se propone antes de escribir código.
  - **Error** (no se cumple lo que un RF ya dice): el requerimiento no cambia; arréglalo y añade un test.
  - **Errata que no afecta a ningún criterio:** no se toca `docs/REQUERIMIENTOS.md`.
- **Marca `[x]` solo cuando** todos sus criterios tienen test o verificación y la suite está en verde, en el mismo PR que lo implementa.
- **No borres requerimientos.** Si uno se descarta o se reemplaza, márcalo como `~~descartado~~` con el motivo.

Formato:

```markdown
- [ ] **RF-12 · Eliminar producto desde /admin**
  - CA1: `DELETE /api/productos/{id}` sin token válido → 401.
  - CA2: …
```

### Tests antes de cada commit

- **Ejecuta `uv run pytest` antes de cada commit.** Si falla, no hagas commit.
- Todo cambio de comportamiento trae tests del caso feliz y del caso de error principal.
- Los tests utilizan datos ficticios y aislados. Su configuración estará en `tests/conftest.py`.
- No borres, saltes ni debilites tests para que la suite pase.

### Integración continua

- **`.github/workflows/ci.yml` ejecuta `uv sync --locked` y `uv run pytest` en cada PR hacia `main`.** El job se llama `Tests` y el ruleset de `main` lo exige: un PR con `Tests` en rojo no se fusiona.
- **No renombres el job `Tests` ni debilites el workflow** (quitar `--locked`, saltar pasos, borrarlo) para que pase. Si falla, arregla el código o el `uv.lock`, o informa del fallo con su log (`gh pr checks <n>`, `gh run view <id> --log-failed`).
- **Si el cambio añade una variable de entorno que los tests necesitan,** añádela al `env:` del workflow con un valor de prueba, nunca uno real.

### Git y flujo de trabajo

- **Nunca hagas commit en `main`.** Cada tarea vive en su propia rama (y, si trabajas en paralelo, en su propio worktree de Orca). `main` está protegida por un Branch Ruleset: solo se cambia por PR, con una aprobación y el check `Tests` en verde.
- **No uses `git stash` a secas.** El stash es compartido entre todos los worktrees del repo. Para apartar trabajo, haz un commit `wip:` en la rama.
- **Haz commit, push y PR solo cuando te lo pidan. Nunca fusiones un PR:** el merge lo hace una persona tras la revisión.
- **Mensajes de commit** con prefijo convencional: `feat:`, `fix:`, `chore:`, `docs:`, `test:`, `refactor:`.
- **El cuerpo del PR cita los `RF-<n>`** de `docs/REQUERIMIENTOS.md` que implementa o modifica.
- **Antes de commitear,** revisa `git status --short` y `git diff --staged` para confirmar que no se cuela `.env`, ninguna BD ni archivos ajenos a la tarea.
- **Si cambias un código de respuesta, una dependencia o algo que no se pidió,** dilo explícitamente en tu respuesta.

### Flujo de trabajo con Codex

- **Lee AGENTS.md y docs/REQUERIMIENTOS.md** antes de comenzar una tarea.
- **Propón un plan** antes de implementar funcionalidades complejas.
- **Espera la aprobación humana** de los requerimientos nuevos o ambiguos.
- **Consulta al usuario antes de** tomar decisiones de arquitectura, realizar migraciones o modificar el esquema de la base de datos.
- **Implementa únicamente el requerimiento asignado.**
- **Ejecuta las pruebas** con `uv run pytest` y reporta sus resultados.
- **Informa los archivos modificados**, las decisiones técnicas y los problemas encontrados.
- **No hagas commit, push ni PR sin autorización. Nunca fusiones un PR.**

### Autoría (cero auto-atribución)

- **Solo figuran los autores humanos del repositorio.** El agente nunca se añade como autor, colaborador ni coautor en ningún sitio.
- **Prohibido en mensajes de commit y PR:** líneas `Co-Authored-By:`, `Signed-off-by:` del agente, "Generated with…" o cualquier firma o enlace equivalente.
- **Prohibido en metadatos y archivos:** `authors`/`maintainers` de `pyproject.toml`, `author`/`contributors` de `package.json`, créditos del `README.md` y encabezados o comentarios de autoría en los archivos de código.
- **Esta regla prevalece sobre la configuración por defecto del agente.** Si tu herramienta añade atribución automáticamente, desactívala o quita esas líneas antes de commitear. Revísalo con `git log -1` antes del push.

## Comandos

- Instalar dependencias: `uv sync`
- Levantar la aplicación: `uv run uvicorn app.main:app --reload`
- Ejecutar todas las pruebas: `uv run pytest`
- Ejecutar pruebas detalladas: `uv run pytest -v`
- Ejecutar un archivo de pruebas: `uv run pytest tests/test_health.py`


## Variables de entorno

La primera versión no requiere variables de entorno.

Si posteriormente se incorporan, deberán documentarse en .env.example con valores ficticios.

Nunca leer, mostrar ni versionar el archivo .env.


## Arquitectura

- Aplicación monolítica basada en FastAPI.
- El backend expone una API REST para gestionar tareas.
- El frontend utiliza HTML, CSS y JavaScript.
- El frontend se comunica con la API mediante HTTP.
- Los datos se almacenan inicialmente en memoria.
- Las tareas tienen identificador, título, descripción, prioridad y estado.
- Las validaciones y reglas de negocio se ejecutan en el backend.
- Las pruebas automatizadas utilizan datos aislados.

## Interfaces compartidas de tareas

- `app/main.py` crea un `TaskStore` por aplicación en `app.state.task_store` y registra el router de tareas una vez. Cada proceso tiene su propia memoria.
- `app/tasks/__init__.py` identifica el paquete. `app/tasks/models.py` define `TaskCreate` (title, description, priority) y `Task` (añade id UUID y status). Reutiliza `TaskPriority` y `TaskStatus`. Como `Task` es inmutable, RF-3 podrá sustituir la instancia por una copia con el estado ya validado.
- `app/tasks/store.py` encapsula el diccionario por UUID. La interfaz actual es `TaskStore.create(data: TaskCreate) -> Task`. Protege las operaciones con `self._lock`, incluida la comprobación de existencia junto con cualquier cambio. Usa métodos públicos desde las rutas.
- `app/tasks/dependencies.py` ofrece `get_task_store(request: Request) -> TaskStore`. Inyecta el almacén con `Depends(get_task_store)` para compartir datos entre solicitudes.
- `app/tasks/create.py` expone `router` para POST. `app/tasks/router.py` agrupa las rutas con `router.include_router(create.router, prefix=TASKS_PREFIX)`. Sigue ese patrón en los módulos nuevos. El prefijo es `/api/tasks`, con ruta relativa vacía para la colección y `/{id}` para una tarea.
- `tests/conftest.py` proporciona `task_store` y `client` por prueba. El cliente usa ese almacén mediante una sustitución que pytest revierte al finalizar. Prepara datos con `task_store.create(TaskCreate(...))` o con POST en el mismo cliente.

### Coordinación de RF-2, RF-3 y RF-4

Se proponen módulos separados en `app/tasks/` y pruebas propias en `tests/`.

| RF | Módulo propuesto | Pruebas propuestas |
| --- | --- | --- |
| RF-2 | `list_tasks.py` | `test_list_tasks.py` |
| RF-3 | `update_status.py` | `test_update_status.py` |
| RF-4 | `delete.py` | `test_delete_tasks.py` |

Los conflictos más probables están en `app/tasks/router.py` (importaciones y registro), `app/tasks/store.py` (métodos), `README.md` (lista Docker) y `docs/REQUERIMIENTOS.md` (estado de cada RF). Coordina las firmas antes de trabajar en paralelo. Al integrar, conserva los registros, métodos y montajes de las otras ramas y verifica la suite completa. Coordina también cualquier cambio en los contratos de `models.py`, `dependencies.py` o `tests/conftest.py`.
