#!/bin/bash
set -e

echo "============================================"
echo " SMA Brain Connectivity — Container Startup"
echo "============================================"

# ── Launch JupyterLab ────────────────────────────────────────────────────────
echo "[jupyter] Starting JupyterLab on port 8888..."
exec jupyter lab \
    --ip=0.0.0.0 \
    --port=8888 \
    --no-browser \
    --allow-root \
    --ServerApp.token='' \
    --ServerApp.password='' \
    --notebook-dir=/lab
