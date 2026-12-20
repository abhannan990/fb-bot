#!/bin/bash
# Adds the free live stream to a server that already has the bot (run server/install.sh first).
# Usage:  bash ~/fb-bot/server/install-live.sh
set -e
cd "$HOME/fb-bot"
git pull -q || true
.venv/bin/pip install -q -r requirements.txt
ENV="$HOME/bot-data/.env"
for k in YOUTUBE_STREAM_KEY FACEBOOK_STREAM_KEY LIVE_TEAM LIVE_HEIGHT; do
  grep -q "^$k=" "$ENV" || echo "$k=" >> "$ENV"
done
sed -i 's/^LIVE_TEAM=$/LIVE_TEAM=Pakistan/; s/^LIVE_HEIGHT=$/LIVE_HEIGHT=720/' "$ENV"

sudo tee /etc/systemd/system/alfha-live.service >/dev/null <<UNIT
[Unit]
Description=Alfha free live cricket stream
After=network-online.target
Wants=network-online.target

[Service]
User=$USER
WorkingDirectory=$HOME/fb-bot
EnvironmentFile=$HOME/bot-data/.env
Environment=BOT_DATA_DIR=$HOME/bot-data
Environment=PYTHONUNBUFFERED=1
ExecStart=$HOME/fb-bot/.venv/bin/python -m live.stream --wait --record $HOME/bot-data/last-stream.mp4
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable -q alfha-live
echo
echo "Live stream installed. Put your YouTube stream key in the settings file:"
echo "   nano ~/bot-data/.env      (YOUTUBE_STREAM_KEY=...)"
echo "Then start it:   sudo systemctl restart alfha-live"
echo "Watch it:        journalctl -u alfha-live -f"
