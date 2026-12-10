#!/usr/bin/env bash
# Set up the research system in place. Safe to re-run; never overwrites local config.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export RESEARCH_ROOT="$ROOT"
HOST=claude
WITH_AGY_CODEX=0
usage() {
  echo "Usage: bash install.sh [--host claude|codex|antigravity]" >&2
  echo "       bash install.sh --host antigravity --with-agy-codex" >&2
  exit 2
}
while [ "$#" -gt 0 ]; do
  case "$1" in
    --host) [ "$#" -ge 2 ] || usage; HOST="$2"; shift 2 ;;
    --with-agy-codex) WITH_AGY_CODEX=1; shift ;;
    *) usage ;;
  esac
done
case "$HOST" in claude|codex|antigravity) ;; *) usage ;; esac
if [ "$WITH_AGY_CODEX" = 1 ]; then
  if [ "$HOST" != antigravity ]; then
    echo "--with-agy-codex requires --host antigravity." >&2
    exit 2
  fi
  if ! command -v agy-codex-register >/dev/null 2>&1; then
    echo "Install agy-codex first. See $ROOT/.agents/mcp-servers/codex-exec/README.md" >&2
    exit 1
  fi
fi
PY="${PYTHON:-python3}"

# Create a venv and install requirements; prefer uv when present (no ensurepip needed).
make_venv() {
  local dir="$1" req="$2"
  [ -x "$dir/bin/python" ] && "$dir/bin/python" -c "import sys" 2>/dev/null && [ -e "$dir/.installed" ] && return 0
  rm -rf "$dir"
  if command -v uv >/dev/null 2>&1; then
    uv venv -q --python "$PY" "$dir" && uv pip install -q --python "$dir/bin/python" -r "$req"
  else
    "$PY" -m venv "$dir" && "$dir/bin/pip" install -q -r "$req"
  fi || { rm -rf "$dir"; echo "venv setup failed for $dir (install uv, or python3-venv)"; return 1; }
  touch "$dir/.installed"
}

echo "RESEARCH_ROOT=$ROOT"
mkdir -p "$ROOT/.tools" "$ROOT/.venvs"
"$PY" "$ROOT/scripts/retire_decider.py"

# Let skills resolve the bundled literature and verification helpers.
mkdir -p "$ROOT/.aris"
[ -e "$ROOT/.aris/installed-skills.txt" ] || printf 'repo_root\t%s\n' "$ROOT/.agents/aris" > "$ROOT/.aris/installed-skills.txt"

# Local config: copied once from the examples, then owned by the user.
copy_once() { [ -e "$2" ] || { cp "$1" "$2"; echo "created $2 (edit it)"; }; }
copy_once "$ROOT/config/image-provider.example.json" "$ROOT/.tools/image-provider.json"
copy_once "$ROOT/config/reviewer.example.json" "$ROOT/.tools/reviewer.json"
"$PY" "$ROOT/scripts/build_skills.py"

if [ "$WITH_AGY_CODEX" = 1 ]; then
  agy-codex-register --project "$ROOT"
fi
if [ "$HOST" != antigravity ]; then
  "$PY" "$ROOT/scripts/configure_codex.py" --host "$HOST"
fi

# Optional: diagram rendering for paper-figure.
if [ "${WITH_DIAGRAMS:-0}" = 1 ]; then
  make_venv "$ROOT/.venvs/nature-diagrams" "$ROOT/.claude/skills/paper-figure/requirements-diagrams.txt"
fi

cat <<MSG

Done. Next:
  1. Edit .tools/image-provider.json and .tools/reviewer.json as needed.
     Unavailable external steps are reported honestly. Ordinary authorized decisions
     in automatic mode are made directly by the main agent.
  2. Optional literature keys as environment variables: EXA_API_KEY,
     SEMANTIC_SCHOLAR_API_KEY, OPENALEX_EMAIL (see .claude/skills/research-lit/SKILL.md).
  3. Start $HOST in $ROOT (use 'agy' for Antigravity; Codex project MCP requires project trust).
     Add 'export RESEARCH_ROOT=$ROOT' to your shell profile if you run the helper scripts by hand.
MSG
