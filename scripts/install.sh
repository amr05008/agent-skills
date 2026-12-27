#!/bin/sh
set -eu

# Links all active skills (or named skills) in this repository into the global
# Agent Skills (~/.agents/skills/<name>) and Claude Code (~/.claude/skills/<name>)
# directories by delegating to each skill's scripts/install-skill-links.sh.

usage() {
  cat <<'USAGE'
Usage:
  scripts/install.sh --dry-run [--force] [skill ...]
  scripts/install.sh --yes [--force] [skill ...]

Links active skills from this checkout into:

  ~/.agents/skills/<name>   (Pi, Antigravity, and other Agent Skills harnesses)
  ~/.claude/skills/<name>   (Claude Code)

When no skill names are given, links every active skill directory containing
both SKILL.md and scripts/install-skill-links.sh.

--dry-run  Show intended changes without writing anything.
--yes      Apply changes.
--force    Repoint existing symlinks that target another checkout (valid with
           --dry-run or --yes). Never overwrites regular files or directories.
USAGE
}

MODE=
FORCE=0
count=$#
i=0
while [ "$i" -lt "$count" ]; do
  arg=$1
  shift
  i=$((i + 1))
  case "$arg" in
    --dry-run)
      [ -z "$MODE" ] || { echo "install: choose either --dry-run or --yes" >&2; exit 2; }
      MODE=--dry-run
      ;;
    --yes)
      [ -z "$MODE" ] || { echo "install: choose either --dry-run or --yes" >&2; exit 2; }
      MODE=--yes
      ;;
    --force) FORCE=1 ;;
    --help|-h) usage; exit 0 ;;
    --)
      while [ "$i" -lt "$count" ]; do
        set -- "$@" "$1"
        shift
        i=$((i + 1))
      done
      break
      ;;
    -*)
      echo "install: unknown option $arg" >&2
      usage >&2
      exit 2
      ;;
    *)
      set -- "$@" "$arg"
      ;;
  esac
done

if [ -z "$MODE" ]; then
  usage >&2
  exit 3
fi

SCRIPT_DIR=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd -P)

if [ "$#" -eq 0 ]; then
  for d in "$REPO_ROOT"/*/; do
    [ -d "$d" ] || continue
    if [ -f "${d}SKILL.md" ] && [ -f "${d}scripts/install-skill-links.sh" ]; then
      set -- "$@" "$(basename -- "${d%/}")"
    fi
  done
fi

if [ "$#" -eq 0 ]; then
  echo "install: no active skills found under $REPO_ROOT" >&2
  exit 2
fi

status=0
for name in "$@"; do
  installer="$REPO_ROOT/$name/scripts/install-skill-links.sh"
  if [ ! -f "$REPO_ROOT/$name/SKILL.md" ] || [ ! -f "$installer" ]; then
    echo "install: '$name' is not an active skill under $REPO_ROOT" >&2
    status=1
    continue
  fi
  if [ "$FORCE" -eq 1 ]; then
    sh "$installer" "$MODE" --force || status=1
  else
    sh "$installer" "$MODE" || status=1
  fi
done

exit "$status"
