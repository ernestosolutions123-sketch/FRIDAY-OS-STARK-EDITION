#!/usr/bin/env bash

set -Eeuo pipefail

# ============================================
# F.R.I.D.A.Y. OS - STARK EDITION 1.0
# UBUNTU BUILD SYSTEM
# ============================================

PROJECT="F.R.I.D.A.Y. OS"
VERSION="1.0"

BUILD_DIR="build"
STAGING_DIR="$BUILD_DIR/staging"
APP_DIR="$STAGING_DIR/opt/friday-os"

echo ""
echo "============================================"
echo "       F.R.I.D.A.Y. OS BUILD SYSTEM"
echo "             STARK EDITION 1.0"
echo "============================================"
echo ""

# 1. Verify Ubuntu

if [[ ! -f /etc/os-release ]]; then
    echo "ERROR: Operating system not detected."
    exit 1
fi

source /etc/os-release

if [[ "$ID" != "ubuntu" ]]; then
    echo "ERROR: Ubuntu is required."
    exit 1
fi

echo "[1/7] Ubuntu detected: $VERSION_ID"

# 2. Verify Python

if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: Python 3 is missing."
    exit 1
fi

echo "[2/7] Python detected:"
python3 --version

# 3. Verify project files

echo "[3/7] Checking project files..."

for file in \
    requirements.txt \
    ai/llm_engine.py \
    ai/memory.py \
    desktop/stark_desktop.py \
    packaging/ubuntu/friday.desktop \
    packaging/ubuntu/friday-autostart.desktop
do
    if [[ ! -f "$file" ]]; then
        echo "ERROR: Missing file: $file"
        exit 1
    fi
done

# 4. Prepare staging filesystem

echo "[4/7] Preparing STARK filesystem..."

mkdir -p "$BUILD_DIR"

rm -rf "$STAGING_DIR"

mkdir -p "$APP_DIR"
mkdir -p "$APP_DIR/data"
mkdir -p "$APP_DIR/logs"

mkdir -p "$STAGING_DIR/usr/local/bin"
mkdir -p "$STAGING_DIR/usr/share/applications"
mkdir -p "$STAGING_DIR/etc/xdg/autostart"

# 5. Copy application files

echo "[5/7] Installing application files..."

cp -r ai "$APP_DIR/"
cp -r desktop "$APP_DIR/"
cp requirements.txt "$APP_DIR/"

find "$APP_DIR" -type d -name "__pycache__" \
    -exec rm -rf {} +

find "$APP_DIR" -type f -name "*.pyc" -delete

# 6. Install launchers and desktop entries

echo "[6/7] Creating STARK launch configuration..."

cat > "$STAGING_DIR/usr/local/bin/friday" <<'EOF'
#!/usr/bin/env bash

cd /opt/friday-os

exec python3 -m desktop.stark_desktop "$@"
EOF

chmod 755 "$STAGING_DIR/usr/local/bin/friday"

cp packaging/ubuntu/friday.desktop \
   "$STAGING_DIR/usr/share/applications/friday.desktop"

cp packaging/ubuntu/friday-autostart.desktop \
   "$STAGING_DIR/etc/xdg/autostart/friday.desktop"

# 7. Generate build information

echo "[7/7] Generating build manifest..."

cat > "$APP_DIR/BUILD_INFO.txt" <<EOF
F.R.I.D.A.Y. OS
STARK EDITION $VERSION

PROJECT: $PROJECT

BASE: Ubuntu
LANGUAGE: Python
FRAMEWORK: PySide6

APPLICATION:
desktop/stark_desktop.py

AI MODULES:
ai/

APPLICATION LAUNCHER:
/usr/local/bin/friday

DESKTOP ENTRY:
/usr/share/applications/friday.desktop

AUTOSTART:
/etc/xdg/autostart/friday.desktop

STATUS:
FILES STAGED SUCCESSFULLY

NOTE:
This package is not a bootable ISO.
EOF

# Create source package

tar -czf "$BUILD_DIR/friday-os-stark-$VERSION.tar.gz" \
    -C "$STAGING_DIR" .

echo ""
echo "============================================"
echo "       STARK BUILD PREPARATION COMPLETE"
echo "============================================"
echo ""
echo "Staging: $STAGING_DIR"
echo "Package: $BUILD_DIR/friday-os-stark-$VERSION.tar.gz"
echo ""
echo "F.R.I.D.A.Y. OS: FILES READY"
echo ""