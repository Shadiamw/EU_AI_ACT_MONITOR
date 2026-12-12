#!/usr/bin/env bash
# Render every Phase 6 diagram source (and the recreated Model 3 source) to PNG and SVG beside it,
# then build the combined PDF docs/models/exports/phase6_models.pdf.
#
# Needs mermaid-cli 11.4.2 and a Chromium. Set MMDC to the mmdc command (default: mmdc on PATH),
# MMDC_CONFIG to a puppeteer config file if Chromium needs one (for example
# {"executablePath": "/path/to/chrome", "args": ["--no-sandbox", "--headless"]}), and CHROME to
# the Chromium binary for the PDF (default: chromium on PATH). Run from the repository root:
#   bash docs/models/build_exports.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
MODELS="$ROOT/docs/models"
MMDC="${MMDC:-mmdc}"
CONFIG_ARGS=()
if [[ -n "${MMDC_CONFIG:-}" ]]; then
  CONFIG_ARGS=(-p "$MMDC_CONFIG")
fi

width_of() {
  case "$1" in
    phase6_state_machine|phase6_notification_outbox) echo 2000 ;;
    phase6_architecture|phase6_deployment|phase6_data_schema) echo 1800 ;;
    *) echo 1600 ;;
  esac
}

for source in "$MODELS"/phase6_*.mmd "$MODELS"/model3-timeline-phase4-source.mmd; do
  name="$(basename "$source" .mmd)"
  width="$(width_of "$name")"
  for format in png svg; do
    $MMDC "${CONFIG_ARGS[@]}" -i "$source" -o "$MODELS/$name.$format" -s 2 -b white -w "$width" -q
  done
  echo "rendered $name (width $width)"
done

python3 "$MODELS/build_pdf.py"
