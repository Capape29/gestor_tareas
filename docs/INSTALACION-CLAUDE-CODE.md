# Instalación de Claude Code

Guía directa para dejar Claude Code listo en tu máquina: instalar, iniciar sesión, configurar permisos básicos y el Modo Advisor, y preparar el `AGENTS.md`/`CLAUDE.md` de un repositorio con `/init`.

> Es la fase 0 y la fase 6 del [plan de instalación completo](PLAN-INSTALACION-EQUIPO.md). Si vas a preparar toda la máquina, sigue ese plan; esta guía sirve sola cuando solo necesitas Claude Code.

---

## 1. Requisitos

| Sistema | Requisito previo |
|---|---|
| 🪟 Windows 10/11 | **Git for Windows** (Claude Code lo usa como shell): `winget install --id Git.Git -e` |
| 🐧 Linux (Ubuntu/Debian) | `curl` y `git`: `sudo apt update && sudo apt install -y curl git` |
| 🍎 macOS | Herramientas de línea de comandos: `xcode-select --install` |

Además, una **cuenta de Claude autorizada para el proyecto**, de la empresa o personal (plan Pro/Max/Team/Enterprise), o una clave de la Anthropic Console. **Si la cuenta es personal, es obligatorio** desactivar antes el uso de tus conversaciones y tu código para entrenar modelos (*opt-out*) en la configuración de privacidad de Anthropic.

## 2. Instalar

Usa el **instalador nativo**. Se actualiza solo y no depende de Node.js. Abre la terminal **sin** permisos de administrador.

🪟 Windows (PowerShell):

```powershell
irm https://claude.ai/install.ps1 | iex
```

🐧 Linux y 🍎 macOS:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Cierra la terminal y abre otra nueva. **Verificar:**

```sh
claude --version
claude doctor        # diagnóstico: tipo de instalación, PATH, actualizaciones
```

Si `claude` no se reconoce, la terminal se abrió antes de instalar: ábrela de nuevo. No edites el PATH a mano sin revisar antes `claude doctor`.

## 3. Iniciar sesión

```sh
cd <carpeta de un repositorio>
claude
```

La primera vez abre el navegador para iniciar sesión. Elige la **cuenta autorizada para el proyecto**, de la empresa o personal. Dentro de la sesión:

- `/login` cambia de cuenta y `/logout` cierra la sesión.
- `/status` muestra con qué cuenta y modelo estás trabajando.

## 4. Permisos básicos

Claude Code pide aprobación antes de editar archivos o ejecutar comandos. **Lee siempre lo que apruebas.**

**Modos** (se alternan con `Shift+Tab` dentro de la sesión):

| Modo | Cuándo usarlo |
|---|---|
| Normal (por defecto) | Pide permiso para cada edición y comando. Úsalo mientras te familiarizas |
| Aceptar ediciones | Edita sin preguntar, pero sigue pidiendo permiso para los comandos |
| Plan | Solo lee y propone un plan, sin tocar nada. Úsalo antes de tareas grandes |

**Reglas del equipo.** Cada repositorio versiona sus permisos en `.claude/settings.json`. La configuración recomendada completa (estos permisos más el [Modo Advisor](#6-modo-advisor-sonnet--opus--haiku)) está en [`.claude/settings.json`](../.claude/settings.json) del repo de plantillas: cópiala a la raíz de cada repo. Como mínimo, bloquea la lectura de secretos y permite los comandos seguros de siempre:

```json
{
  "permissions": {
    "allow": [
      "Bash(uv run pytest *)",
      "Bash(git status *)",
      "Bash(git diff *)",
      "Bash(git log *)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)"
    ]
  }
}
```

- **`.claude/settings.json`** se commitea: son las reglas comunes del repo.
- **`.claude/settings.local.json`** es personal y **no** se commitea (añádelo a `.gitignore`).
- **`~/.claude/settings.json`** aplica a todos tus proyectos.
- Para revisar o editar las reglas desde la sesión: `/permissions`.

No uses `--dangerously-skip-permissions` en tu máquina de trabajo.

## 5. Preparar el repositorio con `/init`

`AGENTS.md`/`CLAUDE.md` es el contrato entre el repo y el agente: comandos, estructura y reglas. Se lee al empezar cada sesión.

1. Dentro del repo, abre `claude` y ejecuta:

   ```text
   /init
   ```

   Claude analiza el código y genera un `CLAUDE.md` con los comandos y la arquitectura que detecta.

2. Fusiona el resultado con la [plantilla de la empresa](../AGENTS-TEMPLATE.md): las **reglas obligatorias** salen de la plantilla, y los comandos y la arquitectura, de lo que generó `/init`. Puedes pedírselo al propio Claude:

   ```text
   Fusiona el CLAUDE.md que acabas de generar con la plantilla <ruta>/AGENTS-TEMPLATE.md:
   conserva todas las reglas obligatorias de la plantilla, rellena sus placeholders con lo
   que detectaste y guarda el resultado como AGENTS.md. Deja CLAUDE.md con una sola línea: @AGENTS.md
   ```

3. Revisa el resultado, súbelo en una rama y ábrelo como PR, como cualquier otro cambio.

## 6. Modo Advisor (Sonnet + Opus + Haiku)

Configuración recomendada del equipo para repartir el trabajo entre modelos:

| Papel | Modelo | Qué hace |
|---|---|---|
| Principal (ejecutor) | **Sonnet** | Lee, edita y ejecuta: hace el trabajo de la sesión |
| Asesor | **Opus** | Lo consulta el ejecutor antes de decisiones difíciles. Corre en el servidor y su consumo cuenta en `/usage` |
| Subagentes | **Haiku** | Búsquedas y tareas delegadas (Explore, agentes propios, compañeros de equipo) |

La regla de cuándo consultar al asesor (arquitectura, migraciones de BD, cambios complejos en varios archivos) está en la sección "Modelos" de [`AGENTS-TEMPLATE.md`](../AGENTS-TEMPLATE.md).

### 6.1 Requisitos

1. **Actualiza Claude Code:**

   ```sh
   claude update
   claude --version     # CLAUDE_CODE_SUBAGENT_MODEL_FORCE necesita v2.1.257 o posterior
   ```

2. **Cuenta compatible.** El asesor es experimental. Funciona con la cuenta de Claude o una clave de la Anthropic Console (y con Claude Platform en AWS o Claude Models en Google Cloud gestionado por Anthropic, desde v2.1.300). **No** está disponible en Amazon Bedrock, Agent Platform de Google Cloud ni Microsoft Foundry.

### 6.2 Configuración

**En cada repo (recomendado):** copia [`.claude/settings.json`](../.claude/settings.json) del repo de plantillas a la raíz del repo y commitéalo. Así todo el equipo trabaja igual en ese proyecto. `.claude/settings.json` **no** debe estar en `.gitignore`; solo `.claude/settings.local.json`.

**Para todos tus proyectos:** añade este bloque a tu `~/.claude/settings.json` global (🪟 `%USERPROFILE%\.claude\settings.json`). Si el archivo ya existe, fusiona las claves en lugar de sustituirlo:

```json
{
  "model": "sonnet",
  "advisorModel": "opus",
  "env": {
    "CLAUDE_CODE_SUBAGENT_MODEL": "haiku",
    "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"
  }
}
```

- **`model`:** el modelo principal de la sesión.
- **`advisorModel`:** el modelo asesor. Equivale a elegirlo con `/advisor`.
- **`CLAUDE_CODE_SUBAGENT_MODEL`:** el modelo de los subagentes que no tienen otro asignado.
- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`:** obliga a usar ese modelo en **todos** los subagentes, también en los que definen su propio `model`. Si un subagente concreto necesita un modelo mayor, quita esta línea.

La configuración del repo (`.claude/settings.json`) prevalece sobre la global. Los cambios en `env` se aplican al abrir una sesión nueva.

### 6.3 Verificar que funciona

Abre una sesión nueva con `claude` dentro del repo y comprueba:

| Comando | Qué debe mostrar |
|---|---|
| `/model` | Sonnet como modelo activo |
| `/advisor` | Opus seleccionado como asesor |
| `/usage` | El consumo de la sesión, con el del asesor incluido |

Para probar el asesor, pide algo como *"consult the advisor before you continue"*: en la transcripción aparece una línea `Advising`.

### 6.4 Revertir

Durante la sesión:

```text
/advisor off      # deja de usar el asesor (o "No advisor" en el selector de /advisor)
/model opus       # vuelve a Opus como modelo principal
```

`/advisor off` guarda el cambio en tu configuración de usuario. Para revertirlo del todo, quita `model`, `advisorModel` y las dos variables de `env` de `~/.claude/settings.json` y, si el repo los versiona, de su `.claude/settings.json` (en una rama y un PR). Para desactivar el asesor por completo en tu máquina: variable de entorno `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`.

## 7. Comprobación final

- [ ] `claude --version` responde y `claude doctor` no muestra errores.
- [ ] `/status` muestra la cuenta autorizada para el proyecto.
- [ ] Si la cuenta es personal, el uso de datos para entrenamiento está desactivado.
- [ ] El repo tiene `AGENTS.md` (y `CLAUDE.md` con `@AGENTS.md`) basado en la plantilla.
- [ ] `.claude/settings.json` bloquea `Read(./.env)`.
- [ ] `/model` muestra Sonnet y `/advisor` muestra Opus (Modo Advisor).

Siguiente paso: si vas a trabajar en varias tareas a la vez, instala Orca con [`INSTALACION-ORCA.md`](INSTALACION-ORCA.md). Los flujos de trabajo están en el [README](../README.md).
