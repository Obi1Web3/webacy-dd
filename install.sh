#!/usr/bin/env bash
set -euo pipefail
sudo mkdir -p /opt/webacy-dd
sudo cp webacy_dd.py requirements.txt /opt/webacy-dd/
[ -f .env ] && sudo cp .env /opt/webacy-dd/.env && sudo chmod 600 /opt/webacy-dd/.env
printf "#!/usr/bin/env bash
set -a
[ -f /opt/webacy-dd/.env ] && source /opt/webacy-dd/.env
[ -f ./.env ] && source ./.env
set +a
exec /usr/bin/python3 /opt/webacy-dd/webacy_dd.py \"\$@\"
" | sudo tee /usr/local/bin/webacy-dd >/dev/null
sudo chmod +x /usr/local/bin/webacy-dd
echo "[+] Installed webacy-dd!"
