#!/usr/bin/env bash

set -Eeuo pipefail

# ============================================
# F.R.I.D.A.Y. OS - STARK EDITION 1.0
# UBUNTU DEPENDENCY INSTALLER
# ============================================

echo ""
echo "============================================"
echo "       STARK DEPENDENCY INSTALLER"
echo "============================================"
echo ""

# Verify Ubuntu
if [[ ! -f /etc/os-release ]]; then
    echo "ERROR: Ubuntu is required."
    exit 1
fi

source /etc/os-release

if [[ "$ID" != "ubuntu" ]]; then
    echo "ERROR: This installer requires Ubuntu."
    exit 1
fi

echo "Ubuntu detected: $VERSION_ID"

# Verify Python 3.12
if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: Python 3 is not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 -c \
    'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')

echo "Python detected: $PYTHON_VERSION"

if [[ "$PYTHON_VERSION" != "3.12" ]]; then
    echo "ERROR: Python 3.12 is required for this build."
    exit 1
fi

# Verify application directory
APP_DIR="/opt/friday-os"

if [[ ! -d "$APP_DIR" ]]; then
    echo "ERROR: F.R.I.D.A.Y. application not found at $APP_DIR"
    exit 1
fi

if [[ ! -f "$APP_DIR/requirements.txt" ]]; then
    echo "ERROR: requirements.txt not found."
    exit 1
fi

# Install system dependencies
echo ""
echo "[1/3] Installing Ubuntu dependencies..."

sudo apt-get update

sudo apt-get install -y \
    python3-venv \
    python3-dev \
    build-essential \
    portaudio19-dev \
    libsndfile1 \
    ffmpeg \
    libgl1 \
    libegl1 \
    libxkbcommon-x11-0 \
    libxcb-cursor0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-render-util0 \
    libxcb-xinerama0 \
    libxcb-xinput0 \
    libxcb-xkb1

# Create isolated Python environment
echo ""
echo "[2/3] Creating Python environment..."

python3 -m venv "$APP_DIR/.venv"

# Install Python dependencies
echo ""
echo "[3/3] Installing F.R.I.D.A.Y. packages..."

"$APP_DIR/.venv/bin/python" -m pip install --upgrade pip

"$APP_DIR/.venv/bin/python" -m pip install \
    -r "$APP_DIR/requirements.txt"

echo ""
echo "============================================"
echo "       INSTALLATION COMPLETED"
echo "============================================"
echo ""
echo "Python: $PYTHON_VERSION"
echo "Environment: $APP_DIR/.venv"
echo ""
echo "F.R.I.D.A.Y. dependencies installed."
echo ""
echo "NOTE: Ollama and AI models are not installed."
echo "============================================"