#!/usr/bin/env bash
set -euo pipefail
if ! command -v blender >/dev/null 2>&1; then
  echo "Blender executable not found. Install Blender and ensure 'blender' is on PATH." >&2
  exit 127
fi
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
blender -b --python blender/scenes/create_ship_scene.py
blender -b production/blender/ship_scene.blend --python blender/scripts/render_scene.py -- --output production/out/blender-ship-test.mp4 --frames 1 90
echo "Done: production/out/blender-ship-test.mp4"
