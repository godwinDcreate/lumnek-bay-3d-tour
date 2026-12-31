#!/bin/sh
# Copies finished Blender renders into public/media at web sizes.
# Usage: scripts/media.sh <renders folder>
set -e
R="$1"; M="$(cd "$(dirname "$0")/.." && pwd)/public/media"
mkdir -p "$M/ring" "$M/rooms" "$M/stills" "$M/loops"
for f in "$R"/ring/*.jpg; do sips -s format jpeg -s formatOptions 74 -Z 1600 "$f" --out "$M/ring/$(basename "$f")" >/dev/null; done
for f in "$R"/rooms/*.jpg; do sips -s format jpeg -s formatOptions 82 "$f" --out "$M/rooms/$(basename "$f")" >/dev/null; done
for n in plan arrival arrival_poster beach_poster; do sips -s format jpeg -s formatOptions 80 -Z 1920 "$R/stills/$n.jpg" --out "$M/stills/$n.jpg" >/dev/null; done
cp "$R/stills/plan.json" "$M/stills/"
for v in arrival beach; do [ -f "$R/loops/$v.mp4" ] && cp "$R/loops/$v.mp4" "$M/loops/" || echo "missing $v.mp4"; done
du -sh "$M"
