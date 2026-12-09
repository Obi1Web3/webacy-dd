#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="/opt/webacy-dd"
BIN_LINK="/usr/local/bin/webacy-dd"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[*] Installing webacy-dd into ${INSTALL_DIR}..."
sudo mkdir -p "${INSTALL_DIR}"
sudo cp "${SRC_DIR}/webacy_dd.py" "${SRC_DIR}/requirements.txt" "${INSTALL_DIR}/"

if [ -f "${SRC_DIR}/.env" ]; then
    sudo cp "${SRC_DIR}/.env" "${INSTALL_DIR}/.env"
    sudo chmod 600 "${INSTALL_DIR}/.env"
fi

sudo python3 -m venv "${INSTALL_DIR}/.venv"
sudo "${INSTALL_DIR}/.venv/bin/pip" install --upgrade pip -q
sudo "${INSTALL_DIR}/.venv/bin/pip" install -r "${INSTALL_DIR}/requirements.txt" -q

sudo tee "${BIN_LINK}" >/dev/null <<'EOF'
#!/usr/bin/env bash
set -a
[ -f /opt/webacy-dd/.env ] && source /opt/webacy-dd/.env
[ -f ./.env ] && source ./.env
set +a
exec /opt/webacy-dd/.venv/bin/python /opt/webacy-dd/webacy_dd.py "$@"
GOF

sudo chmod +x "${BIN_LINK}"
echo "[+] Installed! Test with: webacy-dd scan 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
