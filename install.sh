#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
. /etc/os-release

if [[ "${ID:-}" != ubuntu ]]; then
  echo "This installer supports Ubuntu 20.04 and 22.04. Detected: ${PRETTY_NAME:-unknown}." >&2
  exit 1
fi
case "${VERSION_ID:-}" in
  20.04) imutils=dependency/libimutils.so ;;
  22.04) imutils=dependency/libimutils.so_for_ubuntu22 ;;
  *)
    echo "This installer supports Ubuntu 20.04 and 22.04. Detected: ${PRETTY_NAME:-unknown}." >&2
    exit 1
    ;;
esac

missing=()
[[ -r engine/header.py && -f engine/header.py ]] || missing+=(engine/header.py)
[[ -d engine/bin ]] || missing+=(engine/bin/)
[[ -d dependency/openvino ]] || missing+=(dependency/openvino/)
[[ -r "$imutils" && -f "$imutils" ]] || missing+=("$imutils")
if (( ${#missing[@]} )); then
  printf 'Missing SDK path: %s\n' "${missing[@]}" >&2
  echo "Get face-recognition_engine.zip with your Truverion SDK distribution and extract engine/ and dependency/ into $ROOT." >&2
  exit 2
fi

echo "Installing Ubuntu system dependencies (sudo required)..."
sudo apt-get update -y
sudo apt-get install -y python3 python3-pip python3-venv libcurl4-openssl-dev libssl-dev libtbb-dev

echo "Installing native SDK libraries for Ubuntu $VERSION_ID..."
sudo cp -f "$imutils" /usr/lib/libimutils.so
sudo cp -rf dependency/openvino /usr/lib/

echo "Installing Python dependencies in .venv..."
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip wheel
.venv/bin/python -m pip install -r requirements.txt
chmod +x run_all.sh

echo "Setup complete. Configure FR_LICENSE_KEY or add your authorized license.txt."
echo "Run ./run_all.sh -s for Streamlit, ./run_all.sh -f for FastAPI, or ./run_all.sh for both."
