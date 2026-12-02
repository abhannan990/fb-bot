#!/bin/bash
# One-command setup for a free Ubuntu server (Oracle Cloud Always Free).
# Usage:  curl -sL https://raw.githubusercontent.com/abhannan990/fb-bot/main/server/install.sh | bash
set -e
REPO="${REPO:-https://github.com/abhannan990/fb-bot.git}"
echo "== Installing programs (takes 2-4 minutes) =="
sudo apt-get update -y -q
sudo apt-get install -y -q python3-venv python3-pip git ffmpeg fonts-dejavu-core
cd "$HOME"
if [ ! -d fb-bot ]; then git clone -q "$REPO" fb-bot; else git -C fb-bot pull -q; fi
cd fb-bot
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt
mkdir -p "$HOME/bot-data"
if [ ! -f "$HOME/bot-data/.env" ]; then cp server/env.example "$HOME/bot-data/.env"; fi
chmod 600 "$HOME/bot-data/.env"

sudo tee /etc/systemd/system/fb-bot.service >/dev/null <<UNIT
[Unit]
Description=Facebook sports bot
After=network-online.target
Wants=network-online.target

[Service]
User=$USER
WorkingDirectory=$HOME/fb-bot
EnvironmentFile=$HOME/bot-data/.env
Environment=BOT_DATA_DIR=$HOME/bot-data
Environment=PYTHONUNBUFFERED=1
ExecStart=$HOME/fb-bot/.venv/bin/python -m bot.main --loop
Restart=always
RestartSec=15

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable -q fb-bot

echo
echo "=============================================================="
echo " Installed! Last step: put your keys in the settings file:"
echo "   nano ~/bot-data/.env"
echo " (paste your keys, then press Ctrl+O, Enter, Ctrl+X)"
echo " Then start the bot:"
echo "   sudo systemctl restart fb-bot"
echo " Watch what it does (Ctrl+C to stop watching):"
echo "   journalctl -u fb-bot -f"
echo "=============================================================="
