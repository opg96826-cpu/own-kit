#!/bin/bash
# Full render for own-kit v1. Local: EEVEE via lavapipe (slow, ~60s/frame at 1080x1920).
# Kaggle T4: same command, no VK_ICD_FILENAMES, OWKKT_RAY=1 for ray-traced shadows.
# Usage: ./render_all.sh [frames] [scale] [samples]   (defaults: 0-314, 1.0, 16)
set -e
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/home/hatch/blender/blender-5.3.1-linux-x64/blender}
export VK_ICD_FILENAMES=${VK_ICD_FILENAMES:-/usr/share/vulkan/icd.d/lvp_icd.json}
export OWKKT_RAY=${OWNKIT_RAY:-0}
FRAMES=${1:-0-314}
SCALE=${2:-1.0}
SAMPLES=${3:-16}
"$BLENDER" -b -P blender/scene.py -- --data data --assets assets --out frames \
  --frames "$FRAMES" --samples "$SAMPLES" --scale "$SCALE" --resume
