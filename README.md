# Gestor de tareas

La API permite crear tareas con `POST /api/tasks`, listarlas con `GET /api/tasks`,
actualizar su estado con `PATCH /api/tasks/{id}` y eliminarlas con
`DELETE /api/tasks/{id}`. Puedes comprobar la disponibilidad con `GET /health`.
Abre [Gestor de tareas](http://127.0.0.1:8000/) con el servidor en marcha.
La interfaz usa HTML, CSS y JavaScript nativo. Desde la página puedes crear
tareas, cambiar su estado y confirmar su eliminación. Si se pierde la conexión
durante una operación, actualiza el listado antes de decidir si debes repetirla.

## Tecnologías

- Python 3.13 y uv para gestionar el entorno y las dependencias.
- FastAPI y Uvicorn para servir la API.
- pytest y httpx2 para las pruebas automatizadas.

## Instalación

Con uv instalado, ejecuta desde la raíz del repositorio

```sh
uv sync --locked
```

uv utiliza la versión de Python indicada en `.python-version` y crea el
entorno local `.venv`. La aplicación no requiere variables de entorno.

## Ejecución

```sh
uv run uvicorn app.main:app --reload
```

Abre [la comprobación de disponibilidad](http://127.0.0.1:8000/health).
La respuesta esperada es HTTP 200 con el cuerpo `{"status":"ok"}`.
Para detener el servidor, pulsa Ctrl+C.

## Crear una tarea

En `/docs`, abre `POST /api/tasks` y envía un cuerpo JSON como este.

```json
{"title": "Preparar informe", "description": "Revisar el borrador", "priority": "alta"}
```

Solo se exige `title`, que debe contener texto tras quitar los espacios
exteriores. Si omites `description`, se guarda una cadena vacía. La prioridad
admite `baja`, `media` (predeterminada) y `alta`.

La respuesta 201 incluye los tres campos, un `id` UUID v4 y `status` con
valor `pendiente`. Los datos inválidos y los campos adicionales, incluidos
`id` y `status`, devuelven 422 sin alterar las tareas guardadas.
Cada proceso guarda sus tareas en memoria y las pierde al reiniciarse.

### Errores del cuerpo en POST y PATCH

Si los datos incumplen el modelo, la API devuelve 422 sin modificar las tareas.
Cuando el valor inválido es demasiado profundo o no se puede serializar, la
respuesta 422 conserva el tipo de error (`type`), su ubicación (`loc`) y el
mensaje (`msg`) sin repetir el valor recibido.

Con `Content-Type: application/json`, un JSON incompleto como `{` devuelve
422 con el error `json_invalid`. Si el servidor no puede decodificar el cuerpo,
por ejemplo porque contiene un único byte `0xFF`, devuelve 400. En ambos
casos las tareas permanecen intactas.

## Listar tareas

En `/docs`, ejecuta `GET /api/tasks`. La respuesta HTTP 200 contiene una lista
JSON con todas las tareas del proceso, cada una con `id`, `title`, `description`,
`priority` y `status`. Si no hay tareas, devuelve `[]`.

## Actualizar el estado de una tarea

En `/docs`, abre `PATCH /api/tasks/{id}`, introduce el UUID devuelto al crear
la tarea y envía únicamente el campo obligatorio `status`.

```json
{"status": "en progreso"}
```

Puedes elegir `pendiente`, `en progreso` o `completada` desde cualquier estado,
incluso repetir el actual. La respuesta 200 contiene la tarea completa.
Un UUID inexistente devuelve 404. Un UUID mal formado o un cuerpo que incumple el modelo
devuelve 422 sin modificar las tareas.

## Eliminar una tarea

En `/docs`, abre `DELETE /api/tasks/{id}` y usa el `id` devuelto al crear la tarea.
La eliminación devuelve 204 con el cuerpo vacío. Un UUID válido que no existe
o ya se eliminó devuelve 404. Un UUID malformado devuelve 422.
Al consultar `GET /api/tasks`, la tarea eliminada ya no aparece y las demás
conservan todos sus datos.

## Pruebas

Ejecuta la suite desde la raíz del repositorio. Las pruebas usan un cliente
en memoria y funcionan con el servidor detenido.

```sh
uv run pytest
```

Para comprobar en detalle los casos GET y POST de `/health`, ejecuta
`uv run pytest tests/test_health.py -v`.

### Si Windows bloquea pytest o Uvicorn

El error 4551 indica que una directiva de Control de aplicaciones de Windows
bloqueó la ejecución. También puede afectar a módulos de Python. Para verificar
la suite sin cambiar las políticas de seguridad, inicia Docker Desktop en modo
de contenedores Linux y ejecuta este bloque en PowerShell desde la raíz del
repositorio.

```powershell
$files = @(
    'static/index.html', 'static/css/styles.css', 'static/js/api.js',
    'static/js/app.js', 'tests/test_web.py',
    'pyproject.toml', 'uv.lock', '.python-version',
    'app/__init__.py', 'app/main.py',
    'app/tasks/__init__.py', 'app/tasks/models.py',
    'app/tasks/store.py', 'app/tasks/dependencies.py',
    'app/tasks/router.py', 'app/tasks/create.py', 'app/tasks/validation.py',
    'app/tasks/list_tasks.py', 'app/tasks/update_status.py', 'app/tasks/delete.py',
    'tests/conftest.py', 'tests/test_health.py', 'tests/test_create_tasks.py',
    'tests/test_list_tasks.py', 'tests/test_update_status.py', 'tests/test_delete_tasks.py'
)
$mounts = foreach ($file in $files) {
    '--mount'
    "type=bind,source=$((Resolve-Path -LiteralPath $file).Path),target=/project/$file,readonly"
}
docker run --rm --name gestor-tareas-rf5-tests -w /project @mounts `
    ghcr.io/astral-sh/uv:python3.13-bookworm-slim `
    sh -ec 'uv sync --locked && uv run pytest'
```

Docker monta los archivos indicados en modo de solo lectura. uv crea un
entorno virtual independiente dentro del contenedor y Docker lo elimina
junto con el contenedor al finalizar. Si añades módulos o pruebas, incluye
sus rutas en `$files` para que la verificación los tenga en cuenta.

Para verificar la interfaz en el navegador, reutiliza `$mounts` en la misma
sesión de PowerShell y abre la página principal. Usa Ctrl+C para detenerla.

```powershell
docker run --rm -w /project @mounts -p 127.0.0.1:8000:8000 `
    ghcr.io/astral-sh/uv:python3.13-bookworm-slim `
    sh -ec 'uv sync --locked && uv run uvicorn app.main:app --host 0.0.0.0 --port 8000'
```
