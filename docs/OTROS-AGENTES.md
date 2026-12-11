# Otros agentes: Codex, OpenCode y GitHub Copilot

Los flujos del [README](../README.md) funcionan con cualquier agente de IA. Las reglas (rama por tarea, worktrees, tests antes del commit, PR revisado por otra persona) son las mismas. Esta guía cubre lo que cambia por agente: **instalación, inicio de sesión, qué archivo de instrucciones lee y cómo proteger `.env`**.

Claude Code tiene su propia guía: [`INSTALACION-CLAUDE-CODE.md`](INSTALACION-CLAUDE-CODE.md).

> Estos CLIs cambian rápido. Si un comando de aquí falla, prevalece la documentación oficial enlazada en cada sección; actualiza esta guía en un PR.

---

## 1. Resumen

| | **Claude Code** | **Codex** (OpenAI) | **OpenCode** | **GitHub Copilot CLI** |
|---|---|---|---|---|
| Lee `AGENTS.md` | Vía `CLAUDE.md` con `@AGENTS.md` | ✅ | ✅ (si no hay, lee `CLAUDE.md`) | ✅ (también `CLAUDE.md`: recibe las reglas dos veces, ver [§5](#copilot-cli)) |
| Genera instrucciones con `/init` | ✅ (`CLAUDE.md`) | ✅ (`AGENTS.md`) | Ver su documentación | No documentado |
| Inicio de sesión | `claude` → navegador | `codex` → *Sign in with ChatGPT* | `/connect` dentro de la TUI | `/login` dentro de la sesión |
| Permisos | `.claude/settings.json` | `~/.codex/config.toml` | `opencode.json` | Flags `--allow-tool` / `--deny-tool` |
| Bloquear la **lectura** de `.env` | ✅ `Read(./.env)` | ✅ con *permission profiles* | ✅ `*.env` y `*.env.*` | ❌ no documentado: ver [§5](#copilot-cli) |

**Por qué funciona con todos:** la plantilla [`AGENTS-TEMPLATE.md`](../AGENTS-TEMPLATE.md) deja las reglas en `AGENTS.md`, que es el formato que leen Codex, OpenCode y Copilot. `CLAUDE.md` es solo una línea, `@AGENTS.md`, para Claude Code. No hace falta mantener un archivo de instrucciones por agente.

---

## 2. Reglas comunes, uses el agente que uses

1. **Las reglas del repo viven en `AGENTS.md`.** No crees `.github/copilot-instructions.md`, `GEMINI.md` ni otros archivos con reglas propias: se desincronizan. Si un agente necesita su archivo, que solo remita a `AGENTS.md`.
2. **Cuidado con `/init` en un repo que ya tiene `AGENTS.md`.** El `/init` de Codex (y el de otros agentes) **crea o reescribe `AGENTS.md`**. En un repo existente no lo ejecutes. Si lo haces, revisa el `git diff` y conserva todas las reglas obligatorias de la plantilla.
3. **Protege `.env` en la configuración del agente** y no solo en `AGENTS.md`: las instrucciones se pueden ignorar, los permisos no. Si el agente no permite bloquear archivos concretos (es el caso de Copilot CLI, que además lee sin pedir permiso), sigue las medidas de su sección: [§5](#copilot-cli).
4. **El agente nunca fusiona PRs** ni hace push sin que se lo pidas. Está en la plantilla, y vale para todos.
5. **En Orca,** elige el agente en **⚙️ (engranaje, abajo a la izquierda) → Configuración / Settings**, o al crear el worktree con `--agent <id>` (p. ej. `--agent codex`). Para los demás, usa el id que muestra Orca en su selector de agentes.

---

## 3. Codex (OpenAI)

Documentación: <https://developers.openai.com/codex/cli>

**Instalar:**

- 🐧🍎 y 🪟 con WSL:

  ```bash
  curl -fsSL https://chatgpt.com/codex/install.sh | sh
  ```

- 🪟 **Windows nativo:** Codex funciona en Windows sin WSL, con su propio sandbox. Usa el método de instalación para Windows de la documentación oficial.

**Iniciar sesión:** ejecuta `codex` dentro del repo y elige *Sign in with ChatGPT* con la cuenta autorizada para el proyecto, de la empresa o personal. **Si la cuenta es personal, es obligatorio** desactivar antes el uso de tus conversaciones y tu código para entrenar modelos (*opt-out*) en la configuración de privacidad de OpenAI.

**Instrucciones:** lee `AGENTS.md` desde la raíz del repo hasta la carpeta actual, más un `~/.codex/AGENTS.md` global. **No lee `CLAUDE.md`**, así que en los repos de la empresa las reglas tienen que estar en `AGENTS.md` (como indica la plantilla).

**Permisos** (`~/.codex/config.toml`; también admite `.codex/config.toml` por proyecto si el proyecto es de confianza):

```toml
approval_policy = "on-request"     # pide aprobación cuando lo necesita
sandbox_mode    = "workspace-write" # solo escribe dentro del repo
```

No uses `sandbox_mode = "danger-full-access"` en tu máquina de trabajo. Codex permite además denegar rutas concretas, como `.env`, con *permission profiles*. Consulta la referencia de configuración oficial antes de copiar una sintaxis.

---

## 4. OpenCode

Documentación: <https://opencode.ai/docs/>

**Instalar:**

```bash
curl -fsSL https://opencode.ai/v2/install | bash   # 🐧🍎
brew install anomalyco/tap/opencode-v2             # 🍎 / 🐧 con Homebrew
npm install -g @opencode/cli                       # cualquier sistema con Node.js
```

🪟 OpenCode no se distribuye por gestores de paquetes de Windows: descarga el `.zip` (x64 o ARM64) desde su documentación, o usa `npm`.

**Iniciar sesión:** abre `opencode` y usa `/connect` para conectar el proveedor de modelos autorizado para el proyecto, con una cuenta de la empresa o personal. **Si la cuenta es personal, es obligatorio** desactivar antes el uso de tus conversaciones y tu código para entrenar modelos (*opt-out*) en la configuración de privacidad de ese proveedor.

**Instrucciones:** lee `AGENTS.md` del repo y un `~/.config/opencode/AGENTS.md` global. Si una carpeta no tiene `AGENTS.md`, usa `CLAUDE.md`.

**Proteger `.env`:** por defecto OpenCode **pregunta** antes de leer `*.env` y `*.env.*`. Para denegarlo siempre, añade a `opencode.json` en la raíz del repo:

```jsonc
{
  "permissions": [
    { "action": "read", "resource": "*",              "effect": "allow" },
    { "action": "read", "resource": "*.env",          "effect": "deny" },  // .env
    { "action": "read", "resource": "*.env.*",        "effect": "deny" },  // .env.local, .env.production...
    { "action": "read", "resource": "*.env.example",  "effect": "allow" }  // la plantilla sí se puede leer
  ]
}
```

Gana la última regla que coincide: por eso `*.env.example` va al final, después de la regla que lo deniega junto al resto de `*.env.*`. Esta es la sintaxis de OpenCode v2; si el equipo usa la v1, la sintaxis es distinta (clave `permission`): consulta su página de permisos.

---

## 5. GitHub Copilot

### Copilot CLI

Documentación: <https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli>

**Instalar:**

```sh
winget install GitHub.Copilot              # 🪟
brew install --cask copilot-cli            # 🍎 / 🐧
npm install -g @github/copilot             # cualquier sistema (Node.js 22 o superior)
```

**Iniciar sesión:** ejecuta `copilot` y escribe `/login`. Necesitas una licencia de Copilot, asignada por la organización o personal si está autorizada para el proyecto. **Si la cuenta es personal, es obligatorio** desactivar antes el uso de tus conversaciones y tu código para entrenar modelos (*opt-out*) en la configuración de privacidad de GitHub.

**Instrucciones:** lee `AGENTS.md`, `CLAUDE.md` y `.github/copilot-instructions.md`, y **combina todos los que encuentre**. Con la plantilla de la empresa, `CLAUDE.md` contiene `@AGENTS.md`, y Copilot también resuelve esa referencia, así que **recibe las reglas de `AGENTS.md` dos veces**. No hay conflicto funcional (son las mismas reglas), pero:

- **No copies las reglas a `CLAUDE.md` ni a `.github/copilot-instructions.md`.** Si alguna vez difieren de `AGENTS.md`, Copilot recibirá instrucciones contradictorias.
- **No borres `CLAUDE.md` para evitar la duplicación:** Claude Code lo necesita.

Los cambios en estos archivos no se aplican a una sesión ya abierta: ábrela de nuevo.

**Permisos:** se controlan con flags al lanzar `copilot`, con la forma `tipo(argumento)` (`shell`, `read`, `write`, `url`). Las reglas de denegar siempre ganan, incluso con `--allow-all`:

```sh
copilot --allow-tool='shell(git status)' --deny-tool='shell(git push)'
```

No uses `--allow-all` / `--yolo` en tu máquina de trabajo. Las aprobaciones que guardas quedan en `~/.copilot/permissions-config.json`.

**Proteger `.env` — limitación importante:** Copilot CLI **lee archivos sin pedir permiso** por defecto, y su documentación **no ofrece forma de denegar la lectura de un archivo concreto**: `read` solo se puede permitir o denegar entero. Por eso:

1. **Bloquea al menos la escritura** de los archivos de secretos (`write(...)` sí admite rutas):

   ```sh
   copilot --deny-tool='write(.env)'
   ```

2. **Da por hecho que Copilot puede leer tu `.env`.** En los repos donde lo uses, ese `.env` solo debe tener **valores de desarrollo local** (la BD de Docker, claves de prueba), nunca credenciales de producción ni tokens personales.
3. **Modo estricto**, si un repo maneja secretos que no pueden salir de la máquina: `copilot --deny-tool='read'` impide todas las lecturas de archivos. Es muy limitante, así que en esos repos es mejor usar un agente que sí bloquee rutas (Claude Code, Codex u OpenCode).
4. **Revisa cada comando de shell que te pida aprobar.** Un `shell(...)` puede leer cualquier archivo, así que denegar `cat .env` no es una protección real.

### Copilot en VS Code

Copilot Chat en modo agente también lee `AGENTS.md`. Abre la carpeta del worktree (no la del clon principal) en VS Code, para que trabaje sobre la rama correcta.

---

## 6. Comprobación final

- [ ] El agente abre dentro del repo con la cuenta autorizada para el proyecto.
- [ ] Si la cuenta es personal, el uso de datos para entrenamiento está desactivado.
- [ ] Al preguntarle "¿qué reglas obligatorias tiene este repo?", cita las de `AGENTS.md`.
- [ ] La lectura de `.env` está denegada (Claude Code, Codex, OpenCode). Con Copilot CLI: la escritura está denegada y el `.env` solo tiene valores de desarrollo local.
- [ ] En Orca, un worktree de prueba arranca con tu agente y se elimina sin errores.
