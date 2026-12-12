#!/usr/bin/env bash

set -Eeuo pipefail

# ============================================
# F.R.I.D.A.Y. OS
# STARK EDITION 1.0
# UBUNTU BUILD SYSTEM
# ============================================

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

APP_VERSION="1.0"
BUILD_DIR="$PROJECT_ROOT/build"
STAGING_DIR="$BUILD_DIR/staging"

APP_DIR="$STAGING_DIR/opt/friday-os"
BIN_DIR="$STAGING_DIR/usr/local/bin"
LIB_DIR="$STAGING_DIR/usr/local/lib/friday-os"

echo ""
echo "============================================"
echo "       F.R.I.D.A.Y. OS BUILD SYSTEM"
echo "             STARK EDITION $APP_VERSION"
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

echo "[1/8] Ubuntu detected: $VERSION_ID"

# 2. Verify Python

if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: Python 3 is required."
    exit 1
fi

echo "[2/8] Python detected:"
python3 --version

# 3. Verify project files

echo "[3/8] Checking project structure..."

REQUIRED_FILES=(
    "requirements.txt"
    "ai/llm_engine.py"
    "ai/memory.py"
    "desktop/stark_desktop.py"
    "packaging/ubuntu/install-dependencies.sh"
    "packaging/ubuntu/friday.desktop"
    "packaging/ubuntu/friday-autostart.desktop"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [[ ! -f "$PROJECT_ROOT/$file" ]]; then
        echo "ERROR: Missing file: $file"
        exit 1
    fi
done

# 4. Prepare filesystem

echo "[4/8] Preparing STARK filesystem..."

mkdir -p "$BUILD_DIR"
rm -rf "$STAGING_DIR"

mkdir -p "$APP_DIR/data"
mkdir -p "$APP_DIR/logs"
mkdir -p "$BIN_DIR"
mkdir -p "$LIB_DIR"

mkdir -p "$STAGING_DIR/usr/share/applications"
mkdir -p "$STAGING_DIR/etc/xdg/autostart"

# 5. Copy application

echo "[5/8] Copying application files..."

cp -r "$PROJECT_ROOT/ai" "$APP_DIR/"
cp -r "$PROJECT_ROOT/desktop" "$APP_DIR/"
cp "$PROJECT_ROOT/requirements.txt" "$APP_DIR/"

find "$APP_DIR" -type d -name "__pycache__" \
    -exec rm -rf {} +

find "$APP_DIR" -type f -name "*.pyc" -delete

# 6. Integrate dependency installer

echo "[6/8] Integrating dependency installer..."

cp "$PROJECT_ROOT/packaging/ubuntu/install-dependencies.sh" \
   "$LIB_DIR/install-dependencies.sh"

chmod 755 "$LIB_DIR/install-dependencies.sh"

# 7. Create launcher

echo "[7/8] Creating STARK launcher..."

cat > "$BIN_DIR/friday" <<'EOF'
#!/usr/bin/env bash

APP_DIR="/opt/friday-os"
PYTHON="$APP_DIR/.venv/bin/python"

if [[ ! -x "$PYTHON" ]]; then
    echo "F.R.I.D.A.Y. dependencies are not installed."
    echo "Run: sudo bash /usr/local/lib/friday-os/install-dependencies.sh"
    exit 1
fi

cd "$APP_DIR"

exec "$PYTHON" -m desktop.stark_desktop "$@"
EOF

chmod 755 "$BIN_DIR/friday"

# 8. Configure desktop

echo "[8/8] Configuring STARK desktop..."

cp "$PROJECT_ROOT/packaging/ubuntu/friday.desktop" \
   "$STAGING_DIR/usr/share/applications/friday.desktop"

cp "$PROJECT_ROOT/packaging/ubuntu/friday-autostart.desktop" \
   "$STAGING_DIR/etc/xdg/autostart/friday.desktop"

cat > "$APP_DIR/BUILD_INFO.txt" <<EOF
F.R.I.D.A.Y. OS
STARK EDITION $APP_VERSION

Base: Ubuntu
Language: Python
Framework: PySide6

Main application:
desktop.stark_desktop

Application directory:
/opt/friday-os

Launcher:
/usr/local/bin/friday

Dependency installer:
/usr/local/lib/friday-os/install-dependencies.sh

Build status:
FILES STAGED SUCCESSFULLY

This package is not a bootable ISO.
EOF

# Generate archive

ARCHIVE="$BUILD_DIR/friday-os-stark-$APP_VERSION.tar.gz"

tar -czf "$ARCHIVE" -C "$STAGING_DIR" .

echo ""
echo "============================================"
echo "       STARK BUILD PREPARATION COMPLETE"
echo "============================================"
echo ""
echo "Staging: $STAGING_DIR"
echo "Archive: $ARCHIVE"
echo ""
echo "F.R.I.D.A.Y. OS: FILES READY"
echo "============================================"

# Verify archive

if [[ ! -s "$ARCHIVE" ]]; then
    echo "ERROR: Archive was not generated correctly."
    exit 1
fi

echo "ARCHIVE VERIFIED SUCCESSFULLY"