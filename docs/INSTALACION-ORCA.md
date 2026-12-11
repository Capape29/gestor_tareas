# Instalación de Orca

Guía directa para instalar Orca, elegir dónde viven tus proyectos, enlazar los repositorios Git y elegir el agente de IA (Claude Code en los ejemplos; Codex, OpenCode o Copilot también sirven).

**Orca** crea y gestiona **git worktrees**: copias de trabajo aisladas del mismo repositorio, cada una con su rama, su terminal, su agente de IA y su navegador. Permite trabajar en varias features a la vez sin cambiar de rama ni pisar archivos ajenos. El flujo de uso está en el [README (Flujo 2)](../README.md#flujo-2-trabajo-en-paralelo-con-orca--agentes-de-ia).

> Es la fase 5 del [plan de instalación completo](PLAN-INSTALACION-EQUIPO.md).

---

## 1. Requisitos

- **Git** instalado y configurado (`git config --global user.name/user.email`).
- **GitHub CLI** con sesión iniciada: `gh auth status` → "Logged in to github.com".
- **Tu agente** instalado y con sesión iniciada: [Claude Code](INSTALACION-CLAUDE-CODE.md), o [Codex, OpenCode o Copilot](OTROS-AGENTES.md).

## 2. Instalar

- 🪟 Windows:

  ```powershell
  winget install --id StablyAI.Orca -e
  ```

- 🐧 Linux y 🍎 macOS: descarga el instalador desde el sitio oficial de Orca.

> 🐧 **En Linux, el CLI se llama `orca-ide`.** Fuera de las terminales de Orca, `orca` suele ser el **lector de pantalla de GNOME** (`/usr/bin/orca`), y ejecutarlo empieza a hablar. En el resto de esta guía, donde dice `orca` usa `orca-ide` en Linux.

**Verificar** (con Orca abierto):

```sh
orca status
```

## 3. Ruta base de proyectos

Hay **dos carpetas** que importan, y ninguna puede estar sincronizada con la nube:

| Carpeta | Qué contiene | Valor recomendado |
|---|---|---|
| **Repositorios** (clon principal, rama `main`) | Un clon por proyecto | 🪟 `C:\Desarrollo` o `%USERPROFILE%\Desarrollo` · 🐧🍎 `~/Desarrollo` |
| **Worktrees de Orca** | Una carpeta por tarea | La que Orca trae por defecto (`~/orca/workspaces`), o una carpeta dentro de `Desarrollo/`. Se cambia en **⚙️ (engranaje, abajo a la izquierda) → Configuración / Settings** |

**Prohibido** usar carpetas sincronizadas: **OneDrive, Google Drive, iCloud Drive, Dropbox** o similares. La sincronización corrompe `.git`, bloquea archivos de `.venv` y `node_modules`, y sube secretos (`.env`) a la nube.

- 🪟 **OneDrive:** si tiene activada la copia de seguridad de carpetas, *Documentos* y *Escritorio* están dentro de OneDrive. Compruébalo: `[Environment]::GetFolderPath('MyDocuments')` no debe contener `OneDrive`. Ojo: si tu carpeta de usuario entera está dentro de OneDrive, la ruta por defecto de Orca también lo estaría; en ese caso, cámbiala a `C:\Desarrollo\orca`.
- 🍎 **iCloud:** si "Escritorio y Documentos" está activado, no uses `~/Documents` ni `~/Desktop`.
- **Sin espacios, `ñ` ni tildes** en las rutas.

Estructura sugerida:

```
Desarrollo/
├── clientes/      un repositorio por cliente o encargo
├── productos/     productos propios
└── plantillas/    este repositorio
```

## 4. Enlazar los repositorios

1. **Clona** el repo en la carpeta de repositorios (nunca en una carpeta de worktrees):

   ```sh
   cd ~/Desarrollo/productos            # 🪟: cd $env:USERPROFILE\Desarrollo\productos
   gh repo clone <organización>/<repo>
   ```

2. **Añádelo a Orca**, desde la interfaz (añadir proyecto → elegir la carpeta del clon) o desde la CLI:

   ```sh
   orca repo add --path <ruta absoluta del clon>
   orca repo list                       # el repo aparece con su ruta
   ```

3. **Rama base:** los worktrees nuevos deben partir de `main` actualizado. Si el repo usa otra rama por defecto, fíjala con `orca repo set-base-ref`.

## 5. Elegir el agente

1. Abre **⚙️ (engranaje, abajo a la izquierda) → Configuración / Settings** y elige tu agente por defecto para los worktrees nuevos (Claude Code, Codex u otro de la lista).
2. Si Orca te pide la cuenta del agente, usa la **misma cuenta** con la que iniciaste sesión en tu agente.
3. Prueba que funciona creando un worktree desechable con el agente ya lanzado:

   ```sh
   orca worktree create --repo name:<repo> --name prueba-orca --agent claude --no-parent --activate
   ```

   Con otro agente, cambia `--agent claude` por el suyo (p. ej. `--agent codex`). Debe abrirse el worktree con una terminal y el agente dentro. Pídele algo inocuo, como "resume este repo en 3 líneas", y luego elimínalo:

   ```sh
   orca worktree rm --worktree name:prueba-orca --delete-branch
   ```

## 6. Comprobación final

- [ ] `orca status` (🐧 `orca-ide status`) responde.
- [ ] `orca repo list` muestra tus repositorios con rutas **fuera** de carpetas sincronizadas.
- [ ] La carpeta de worktrees de Orca tampoco está en una carpeta sincronizada.
- [ ] Un worktree de prueba abre tu agente y se elimina sin errores.

Siguiente paso: el [Flujo 2 del README](../README.md#flujo-2-trabajo-en-paralelo-con-orca--agentes-de-ia).
