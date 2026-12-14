#!/bin/bash
# Full render for own-kit v1. Local: EEVEE via lavapipe (slow, ~60s/frame at 1080x1920).
# Kaggle T4: same command, no VK_ICD_FILENAMES, OWKKT_RAY=1 for ray-traced shadows.
# Usage: ./render_all.sh [frames] [scale] [samples]   (defaults: 0-314, 1.0, 16)
# CHUNKED (Dec 14 fix): Blender segfaults (exit 139, velocity geometry buffer)
# after ~8+ frames in one process. Render max CHUNK frames per Blender process;
# --resume skips frames already on disk, so a crashed chunk loses <=CHUNK frames.
set -u
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/home/hatch/blender/blender-5.3.1-linux-x64/blender}
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
export OWKKT_RAY=${OWNKIT_RAY:-0}
FRAMES=${1:-0-314}
SCALE=${2:-1.0}
SAMPLES=${3:-16}
CHUNK=${CHUNK:-4}

# Expand spec ("a-b" or "a,b,c") to a frame list
LIST=$(python3 - "$FRAMES" <<'EOF'
import sys
spec = sys.argv[1]
out = []
for part in spec.split(','):
    part = part.strip()
    if '-' in part:
        a, b = part.split('-', 1)
        out += list(range(int(a), int(b) + 1))
    elif part:
        out.append(int(part))
print(' '.join(map(str, out)))
EOF
)

set -- $LIST
TOTAL=$#
echo "render_all: $TOTAL frames, chunk=$CHUNK"
while [ $# -gt 0 ]; do
  BATCH=""
  N=0
  while [ $# -gt 0 ] && [ $N -lt $CHUNK ]; do
    BATCH="${BATCH:+$BATCH,}$1"; shift; N=$((N+1))
  done
  echo "=== chunk frames: $BATCH ==="
  "$BLENDER" -b -P blender/scene.py -- --data data --assets assets --out frames \
    --frames "$BATCH" --samples "$SAMPLES" --scale "$SCALE" --resume
  RC=$?
  if [ $RC -ne 0 ]; then
    echo "chunk $BATCH failed rc=$RC — retrying frame by frame"
    for F in $(echo "$BATCH" | tr ',' ' '); do
      "$BLENDER" -b -P blender/scene.py -- --data data --assets assets --out frames \
        --frames "$F" --samples "$SAMPLES" --scale "$SCALE" --resume || echo "frame $F FAILED rc=$?"
    done
  fi
done
ls frames/*.jpg 2>/dev/null | wc -l
