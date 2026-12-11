# Gestor de tareas

Aplicación web para gestionar tareas de proyectos. La versión inicial permite
comprobar la disponibilidad de la API mediante `GET /health`. La gestión de
tareas y la interfaz web siguen pendientes.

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
    'pyproject.toml', 'uv.lock', '.python-version',
    'app/__init__.py', 'app/main.py',
    'tests/conftest.py', 'tests/test_health.py'
)
$mounts = foreach ($file in $files) {
    '--mount'
    "type=bind,source=$((Resolve-Path -LiteralPath $file).Path),target=/project/$file,readonly"
}
docker run --rm -w /project @mounts `
    ghcr.io/astral-sh/uv:python3.13-bookworm-slim `
    sh -ec 'uv sync --locked && uv run pytest'
```

Docker monta los archivos indicados en modo de solo lectura. uv crea un
entorno virtual independiente dentro del contenedor y Docker lo elimina
junto con el contenedor al finalizar. Si añades módulos o pruebas, incluye
sus rutas en `$files` para que la verificación los tenga en cuenta.
