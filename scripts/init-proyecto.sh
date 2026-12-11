#!/usr/bin/env bash
# Convierte un repositorio recién creado desde plantillas-equipo en un proyecto limpio.
# Uso: ./scripts/init-proyecto.sh [--force]
set -euo pipefail

# Todo va dentro de main(): el script se borra a sí mismo y bash lee los archivos por partes.
main() {
    local force=0 origin ruta inicio raiz
    case "${1:-}" in
        "") ;;
        --force) force=1 ;;
        *) echo "Uso: $0 [--force]" >&2; exit 2 ;;
    esac

    # Se guarda antes de cambiar a la raíz: hace falta para saber desde dónde se lanzó.
    inicio="$(pwd -P)"
    cd "$(dirname "$0")/.."
    raiz="$(pwd -P)"
    local sobrantes=(docs proyectos postgres templates scripts AGENTS-TEMPLATE.md README.md)

    for ruta in AGENTS-TEMPLATE.md templates/ci.yml templates/.gitignore; do
        if [ ! -f "$ruta" ]; then
            echo "Error: falta $ruta. ¿El proyecto ya está inicializado? No se ha cambiado nada." >&2
            exit 1
        fi
    done

    # No borrar la carpeta en la que está la terminal (en minúsculas: Windows y macOS no distinguen).
    local aqui carpeta
    aqui="$(printf '%s/' "$inicio" | tr '[:upper:]' '[:lower:]')"
    for ruta in "${sobrantes[@]}"; do
        carpeta="$(printf '%s/%s/' "$raiz" "$ruta" | tr '[:upper:]' '[:lower:]')"
        if [[ "$aqui" == "$carpeta"* ]]; then
            echo "Error: estás dentro de '$ruta/', que se va a borrar. No se ha cambiado nada." >&2
            echo "Sal a la raíz del proyecto (cd ..) y vuelve a ejecutar: ./scripts/init-proyecto.sh" >&2
            exit 1
        fi
    done

    # Protección: no vaciar por error el propio repositorio de plantillas.
    origin="$(git config --get remote.origin.url 2>/dev/null || true)"
    if [ "$force" -eq 0 ] && [[ "$(printf '%s' "$origin" | tr '[:upper:]' '[:lower:]')" =~ [/:]plantillas-equipo(\.git)?/?$ ]]; then
        echo "Error: 'origin' apunta al repositorio de plantillas ($origin). No se ha cambiado nada." >&2
        echo "Crea tu proyecto con 'Use this template', o quita ese remoto (git remote remove origin)." >&2
        echo "Para continuar de todos modos: $0 --force" >&2
        exit 1
    fi

    [ -f AGENTS.md ] || cp AGENTS-TEMPLATE.md AGENTS.md
    mkdir -p .github/workflows
    cp templates/ci.yml .github/workflows/ci.yml
    cp templates/.gitignore .gitignore
    [ -f CLAUDE.md ] || printf '@AGENTS.md\n' > CLAUDE.md

    if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        git rm -rfq --ignore-unmatch -- "${sobrantes[@]}"
        git -c core.safecrlf=false add -- .gitignore AGENTS.md CLAUDE.md .github/workflows/ci.yml
    fi
    # Lo que no estuviera rastreado por Git (o todo, si no hay repositorio).
    rm -rf -- "${sobrantes[@]}"

    cat <<'RESUMEN'

Proyecto inicializado. Se conservan:
  .claude/                   configuración de Claude Code del equipo
  AGENTS.md                  reglas para los agentes
  CLAUDE.md                  apunta a AGENTS.md
  .github/workflows/ci.yml   CI con uv + pytest
  .gitignore                 para Python / FastAPI / uv

Antes del commit inicial:
  1. Completa los <placeholders> de AGENTS.md y borra su comentario inicial.
  2. Crea docs/REQUERIMIENTOS.md (formato en AGENTS.md).
  3. Prepara y revisa los cambios: git add -A, git status  y  git diff --staged
RESUMEN
}

main "$@"; exit
