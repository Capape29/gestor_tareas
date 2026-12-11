# Plantillas del equipo

Manual de trabajo del equipo con IA: cómo instalar las herramientas, cómo preparar cada repositorio y los dos flujos de trabajo que seguimos: **un agente de IA trabajando solo** y **Orca + agentes en paralelo**.

Los flujos sirven con cualquier agente: **Claude Code** (el que usamos en los ejemplos), **Codex**, **OpenCode** o **GitHub Copilot**. Todos leen las mismas reglas desde el `AGENTS.md` de cada repo.

> **Regla de oro:** nadie trabaja directamente sobre `main`. Cada tarea vive en su propia rama y su propio PR, y otra persona lo revisa antes del merge.

## Índice rápido

| Archivo | Qué es |
|---|---|
| [`AGENTS-TEMPLATE.md`](AGENTS-TEMPLATE.md) | Plantilla para el `AGENTS.md` / `CLAUDE.md` de cada repositorio (placeholders `<NOMBRE_PROYECTO>`, `<STACK>`, `<COMANDO_TEST>`) |
| [`docs/REQUERIMIENTOS-EJEMPLO.md`](docs/REQUERIMIENTOS-EJEMPLO.md) | Plantilla del `docs/REQUERIMIENTOS.md` que mantiene cada repositorio (implementados `[x]`, pendientes `[ ]`, criterios de aceptación) |
| [`docs/INSTALACION-CLAUDE-CODE.md`](docs/INSTALACION-CLAUDE-CODE.md) | Instalar Claude Code (Windows, Linux, macOS), iniciar sesión, permisos básicos, Modo Advisor y `/init` |
| [`.claude/settings.json`](.claude/settings.json) | Configuración recomendada de Claude Code para copiar en cada repo: Modo Advisor (Sonnet + Opus asesor + subagentes en Haiku) y bloqueo de lectura de `.env` |
| [`docs/OTROS-AGENTES.md`](docs/OTROS-AGENTES.md) | Codex, OpenCode y GitHub Copilot: instalación, inicio de sesión, qué archivo de instrucciones leen y cómo proteger `.env` |
| [`docs/INSTALACION-ORCA.md`](docs/INSTALACION-ORCA.md) | Instalar Orca, ruta base de proyectos, enlazar repos y elegir el agente |
| [`docs/PLAN-INSTALACION-EQUIPO.md`](docs/PLAN-INSTALACION-EQUIPO.md) | Instalación completa del entorno por fases (Git, Node, uv, Docker, gh, herramientas, Orca, Claude Code) |
| [`docs/PROMPT-SETUP-CLAUDE.md`](docs/PROMPT-SETUP-CLAUDE.md) | Prompt para que Claude Code audite tu máquina e instale solo lo que falta según el plan |
| [`docs/GUIA-STACK.md`](docs/GUIA-STACK.md) | Referencia técnica: Python con uv, arquitectura (monolito o frontend separado), comandos esenciales y problemas conocidos |
| [`postgres/`](postgres/) | `compose.yaml` y `.env.example` base de PostgreSQL para copiar en cada proyecto |
| [`templates/ci.yml`](templates/ci.yml) | Workflow de GitHub Actions (uv + pytest, PostgreSQL opcional) para copiar en `.github/workflows/ci.yml` de cada proyecto. Ver la [guía del stack §6](docs/GUIA-STACK.md#6-integración-continua-github-actions) |
| [`templates/.gitignore`](templates/.gitignore) | `.gitignore` para proyectos Python / FastAPI / uv |
| [`scripts/`](scripts/) | `init-proyecto.ps1` / `init-proyecto.sh`: dejan limpio un repo recién creado desde esta plantilla. Ver [Crear un proyecto nuevo](#crear-un-proyecto-nuevo) |
| [`proyectos/`](proyectos/) | Casos prácticos y notas históricas de proyectos concretos (p. ej. [`TiendaAcuarios`](proyectos/TiendaAcuarios/README.md)) |

## Primeros pasos para un miembro nuevo

1. **Prepara tu máquina** con el [plan de instalación](docs/PLAN-INSTALACION-EQUIPO.md), a mano o con el [prompt de setup](docs/PROMPT-SETUP-CLAUDE.md). Si solo te faltan las herramientas de IA: tu agente ([Claude Code](docs/INSTALACION-CLAUDE-CODE.md), o [Codex, OpenCode o Copilot](docs/OTROS-AGENTES.md)) y [Orca](docs/INSTALACION-ORCA.md).
2. **Lee este README completo** y la [guía del stack](docs/GUIA-STACK.md) antes de tocar cualquier repositorio.
3. **En cada repositorio nuevo,** [créalo desde esta plantilla](#crear-un-proyecto-nuevo).
4. Tras el primer PR con el check `Tests` en verde, protege `main` con el [Branch Ruleset](docs/PLAN-INSTALACION-EQUIPO.md#31-proteger-main-con-un-branch-ruleset).

> **Autoría:** en commits, PRs, `pyproject.toml`, `package.json`, `README.md` y encabezados de archivo solo figuran personas. Ningún agente se añade como autor ni con `Co-Authored-By`; si tu herramienta lo hace por defecto, desactívalo. Ver la sección "Autoría" de [`AGENTS-TEMPLATE.md`](AGENTS-TEMPLATE.md).

## Crear un proyecto nuevo

1. **Una sola vez en este repo:** activa *Settings → General → Template repository* (hace falta ser administrador).
2. En GitHub, pulsa **Use this template → Create a new repository** y clona el repo nuevo.
3. Dentro del clon, crea una rama y ejecuta el script de tu sistema:

   ```sh
   git switch -c chore/init-proyecto
   ./scripts/init-proyecto.sh          # Linux / macOS
   .\scripts\init-proyecto.ps1          # Windows (PowerShell)
   ```

   Si Windows bloquea el script: `powershell -ExecutionPolicy Bypass -File scripts\init-proyecto.ps1`.

4. Completa `AGENTS.md` y **revisa el resultado** antes de commitear: `git add -A`, `git status` y `git diff --staged`.

El script crea `AGENTS.md`, `CLAUDE.md` (`@AGENTS.md`) y `.github/workflows/ci.yml`, reemplaza el `.gitignore` por [`templates/.gitignore`](templates/.gitignore) y conserva `.claude/`. **Borra** `docs/`, `proyectos/`, `postgres/`, `templates/`, `scripts/`, `AGENTS-TEMPLATE.md` y `README.md`. Si `AGENTS.md` o `CLAUDE.md` ya existen, no los toca. No lo ejecutes en un proyecto con documentación propia en esas rutas.

Después:

- Completa los placeholders de `AGENTS.md` y crea `docs/REQUERIMIENTOS.md` a partir de [`docs/REQUERIMIENTOS-EJEMPLO.md`](docs/REQUERIMIENTOS-EJEMPLO.md) (consúltalo en este repo: el proyecto nuevo ya no lo tiene).
- Si usa PostgreSQL, copia [`postgres/`](postgres/) desde este repo.
- Antes del primer PR, inicializa el proyecto con uv, añade `pytest` y `httpx2` y al menos un test: sin eso, el check `Tests` sale en rojo.

En un **repositorio que ya existe**, no uses el script: copia a mano `AGENTS-TEMPLATE.md` (como `AGENTS.md`), `.claude/settings.json`, `templates/ci.yml` y las líneas de `templates/.gitignore` que falten.

## ¿Qué flujo uso?

| Situación | Flujo |
|---|---|
| Una tarea puntual, un bug, un cambio pequeño; trabajas tú solo en el repo | [Flujo 1: un agente](#flujo-1-trabajo-con-un-agente-de-ia-tareas-puntuales--solo) |
| Varias features a la vez (tuyas o de varios agentes), o el repo lo tocan varias personas al mismo tiempo | [Flujo 2: Orca + agentes](#flujo-2-trabajo-en-paralelo-con-orca--agentes-de-ia) |

Los dos flujos terminan igual: tests en verde → PR → revisión de otra persona → merge.

---

## Flujo 1: Trabajo con un agente de IA (tareas puntuales / solo)

```
main actualizado → rama feature → AGENTS.md/CLAUDE.md → requerimiento en docs/REQUERIMIENTOS.md → implementación → tests → commit + push → PR → revisión → merge
```

### 1.1 Crea la rama de la tarea

```sh
git switch main
git pull --ff-only
git switch -c feat/<nombre-corto>       # o fix/..., docs/..., chore/...
```

### 1.2 Comprueba `AGENTS.md` / `CLAUDE.md`

- **Existe y está al día:** comandos, estructura y reglas reflejan el estado actual del repo.
- **No existe:** créalo a partir de [`AGENTS-TEMPLATE.md`](AGENTS-TEMPLATE.md) (con Claude Code, ver el [paso 5 de su guía](docs/INSTALACION-CLAUDE-CODE.md#5-preparar-el-repositorio-con-init)).
- **Ya existe: no ejecutes `/init`.** En varios agentes (p. ej. Codex), `/init` crea o reescribe `AGENTS.md` y puede borrar las reglas obligatorias. Ver [otros agentes](docs/OTROS-AGENTES.md#2-reglas-comunes-uses-el-agente-que-uses).
- **La tarea cambia** comandos, estructura, variables de entorno o reglas de negocio: el mismo PR actualiza `AGENTS.md`.

### 1.3 Registra el requerimiento

Antes de escribir código, la funcionalidad tiene que estar en `docs/REQUERIMIENTOS.md` como `[ ]`, con su ID (`RF-<n>`) y criterios de aceptación verificables. Si no está, pide al agente que proponga el texto y apruébalo antes de que implemente. Al terminar, el mismo PR la marca `[x]`. Formato: [`docs/REQUERIMIENTOS-EJEMPLO.md`](docs/REQUERIMIENTOS-EJEMPLO.md).

No todo cambio es un RF nuevo. Un **ajuste** a algo que ya existe se anota en su RF, añadiendo o corrigiendo criterios; un **error** (no se cumple lo que el RF ya dice) se arregla con un test, sin cambiar el requerimiento. La regla completa está en la sección "Requerimientos" de [`AGENTS-TEMPLATE.md`](AGENTS-TEMPLATE.md).

### 1.4 Implementa con el agente

Abre tu agente dentro del repo:

| Claude Code | Codex | OpenCode | Copilot CLI |
|---|---|---|---|
| `claude` | `codex` | `opencode` | `copilot` |

- **Para tareas grandes, pide primero un plan** antes de que toque nada (en Claude Code: modo Plan con `Shift+Tab`).
- **Trabaja con aprobación de comandos.** No uses los modos que lo aprueban todo (`--dangerously-skip-permissions`, `danger-full-access`, `--yolo`).
- **Da encargos completos y verificables:** qué construir, con qué restricciones y cómo se valida. Ej.: "endpoint X que devuelve Y, con tests del caso feliz y del error Z".
- **Pide que verifique de verdad:** que ejecute los tests, levante el servidor o llame a la API. Que escriba el código no basta.
- **Revisa lo que reporta.** Si cambió algo que no pediste (un código HTTP, una dependencia), tiene que decirlo.

### 1.5 Valida con los tests

```sh
<COMANDO_TEST>          # el del AGENTS.md del repo, p. ej. uv run pytest
```

**Sin tests en verde no hay commit.** Aplica también al agente.

### 1.6 Commit, push y PR

```sh
git status --short                      # ¿aparece .env, una BD local o algo inesperado?
git diff --staged                       # revisa lo que realmente se va a subir
git commit -m "feat: <qué cambia>"      # prefijos: feat, fix, chore, docs, test, refactor
git push -u origin feat/<nombre-corto>
gh pr create --base main --title "feat: <qué cambia>" --body "Qué cambia... Cómo se probó..."
```

El cuerpo del PR dice **qué cambia**, **cómo se probó** y qué **`RF-<n>`** cubre. Si cierra un issue, incluye `Closes #<n>`. Antes del push, `git log -1` no debe mostrar ninguna línea `Co-Authored-By` ni firma de un agente.

### 1.7 Revisión y merge

- **Otra persona del equipo revisa** y aprueba el PR. Nadie fusiona su propio PR sin revisión, y el agente nunca fusiona.
- Tras la aprobación: `gh pr merge <n> --merge --delete-branch`, y vuelve a `main` con `git switch main && git pull --ff-only`.

---

## Flujo 2: Trabajo en paralelo con Orca + agentes de IA

Para features concurrentes. Cada tarea vive en su **propio worktree de Orca**: otra carpeta, otra rama y otro agente, sobre el mismo repositorio. Instalación y configuración: [`docs/INSTALACION-ORCA.md`](docs/INSTALACION-ORCA.md).

Cada worktree puede llevar un agente distinto: en los comandos de abajo, cambia `--agent claude` por el de tu agente (p. ej. `--agent codex`) o elige el agente por defecto en **⚙️ → Configuración / Settings** de Orca.

```
Crear worktree en Orca → preparar el worktree (.env, dependencias, BD) → AGENTS.md/CLAUDE.md → requerimiento → implementar
→ tests → gh pr create → revisión de otro miembro → merge a main → cerrar worktree
```

### 2.1 Crea un worktree aislado por tarea

Desde la interfaz de Orca: **nuevo worktree** en el repo, con nombre descriptivo y `main` como base. O desde la CLI:

```sh
orca worktree create --repo name:<repo> --name feat-<tarea> --branch feat/<tarea> --base-branch main --no-parent --agent claude --activate
# con el encargo ya escrito:
orca worktree create --repo name:<repo> --name feat-<tarea> --branch feat/<tarea> --base-branch main --no-parent --agent claude --prompt "Implementa ..."
# si la tarea viene de un issue de GitHub:
orca worktree create --repo name:<repo> --name issue-<n> --issue <n> --no-parent --agent claude
```

### 2.2 Reglas críticas de los worktrees

1. **Nacen sin `.env`, sin `.venv` ni BD local.** Git solo copia lo versionado: todo lo ignorado (`.env`, `.venv/`, `node_modules/`, `*.db`) falta en un worktree nuevo. Antes de trabajar, prepáralo:

   ```sh
   cp .env.example .env      # y rellena tus valores locales (nunca datos reales en .env.example)
   uv sync                   # o el comando de dependencias del AGENTS.md (npm install, etc.)
   ```

   Si el proyecto usa PostgreSQL en Docker ([`postgres/`](postgres/)), el volumen depende del nombre de la carpeta: cada worktree arranca con **una BD vacía**. Levántala (`docker compose up -d`), aplica migraciones/seeds y, si corres varias a la vez, usa un `DB_PORT` distinto en cada `.env`.
2. **Un worktree por tarea.** No reutilices un worktree para otra cosa.
3. **Nombra el worktree como la rama:** `feat-login` ↔ `feat/login`, `fix-stock-negativo` ↔ `fix/stock-negativo`.
4. **Nunca trabajes en `main`.** El clon principal (el de `main`) solo se usa para `git pull` y para probar lo ya fusionado.
5. **`git stash` es compartido entre todos los worktrees.** No uses `git stash` / `git stash pop` a secas: puedes sacar el stash de otro. Para apartar trabajo, haz un commit `wip: ...` en tu rama.
6. **Una rama no puede estar abierta en dos worktrees a la vez.** Por eso `gh pr merge --delete-branch` no borra la rama local mientras exista su worktree (solo la remota). Ciérralo en el paso 2.6.
7. **Puertos distintos** si levantas servidores en varios worktrees a la vez: `--port 8001`, `--port 8002`, etc.

### 2.3 Implementa con el agente en el worktree

Igual que en los pasos [1.3](#13-registra-el-requerimiento) y [1.4](#14-implementa-con-el-agente): el requerimiento se registra en `docs/REQUERIMIENTOS.md` antes de escribir código y el agente lee el `AGENTS.md` del repo al empezar. Si usas Copilot en VS Code, abre la carpeta del worktree, no la del clon principal. Usa el **navegador de Orca** del worktree para que verifique el frontend.

### 2.4 Valida con los tests

```sh
<COMANDO_TEST>          # dentro del worktree, p. ej. uv run pytest
```

Sin tests en verde no hay commit. Revisa `git status --short` y `git diff --staged` antes de commitear: que no se cuele `.env` ni ninguna BD.

### 2.5 PR, revisión y merge a `main`

```sh
git commit -m "feat: <qué cambia>"
git push -u origin feat/<tarea>
gh pr create --base main --title "feat: <qué cambia>" --body "Qué cambia... Cómo se probó... Closes #<n>"
```

- **Otro miembro del equipo revisa** el PR. Si pide cambios, se hacen en el mismo worktree y se suben a la misma rama.
- **Merge tras la aprobación:** `gh pr merge <n> --merge --delete-branch`.
- **Actualiza el clon principal** y comprueba que `main` sigue en verde:

  ```sh
  git -C <ruta-del-clon-principal> pull --ff-only
  # dentro del clon principal:
  uv sync && <COMANDO_TEST>
  ```

### 2.6 Cierra el worktree

Desde Orca (eliminar worktree) o desde la CLI:

```sh
orca worktree rm --worktree name:feat-<tarea> --delete-branch
# alternativa solo con git, desde fuera de esa carpeta:
git worktree remove <ruta-del-worktree>
git branch -D feat/<tarea>
```

Si el worktree levantó su propia BD en Docker, bórrala antes desde su carpeta con `docker compose down -v` (borra los datos a propósito).

---

## Mantener estas plantillas

- Las guías de este repo son **genéricas**: nada específico de un proyecto. Los casos prácticos van en [`proyectos/<NombreProyecto>/`](proyectos/).
- Cambios a estas plantillas: rama + PR, como cualquier otro repo.
