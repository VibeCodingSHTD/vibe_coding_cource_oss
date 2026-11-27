#!/usr/bin/env bash
# check-slides-md-only.sh — Ensure slides/ directories contain only .md files (and referenced images)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
GIT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SLIDES_GLOB="$GIT_ROOT/docs/coursewares/*/slides"

VIOLATIONS=0

shopt -s nullglob
for slides_dir in $SLIDES_GLOB; do
  [[ -d "$slides_dir" ]] || continue

  while IFS= read -r -d '' file; do
    # Skip hidden files
    base=$(basename "$file")
    [[ "$base" == .* ]] && continue

    # Allowed: .md and image files referenced by slides
    ext="${base##*.}"
    case "$ext" in
      md|png|jpg|jpeg|webp|gif|svg) ;;
      *)
        rel="${file#$GIT_ROOT/}"
        echo "  VIOLATION: $rel (forbidden file type: .$ext)"
        VIOLATIONS=$((VIOLATIONS + 1))
        ;;
    esac
  done < <(find "$slides_dir" -type f -print0)
done

if [[ "$VIOLATIONS" -gt 0 ]]; then
  echo ""
  echo "ERROR: Found $VIOLATIONS forbidden file(s) in slides/ directories."
  echo "Rule: slides/ must contain only .md and image files (see docs/rules/slides-markdown-only.md)"
  echo ""
  echo "To fix: remove non-.md files or move them elsewhere."
  echo "To bypass: SKIP_SLIDES_CHECK=1 git commit ..."
  exit 1
fi

echo "  OK: slides/ directories contain only .md files"
