#!/bin/sh
set -e

REPO_RAW="https://raw.githubusercontent.com/helladumb5-oss/yt-gui/main"
TARGET="$HOME/Documents/yt-gui.py"
PROFILE="$HOME/Documents/.profile"
ALIAS_LINE="alias yt-gui='python3 ~/Documents/yt-gui.py'"

mkdir -p "$HOME/Documents"

echo "Downloading yt-gui.py..."
curl -fsSL "$REPO_RAW/yt-gui.py" -o "$TARGET"

touch "$PROFILE"
if ! grep -Fq "alias yt-gui=" "$PROFILE"; then
  echo "" >> "$PROFILE"
  echo "$ALIAS_LINE" >> "$PROFILE"
fi

echo ""
echo "Installed yt-gui to $TARGET"
echo "Run the following to start:"
echo "  source ~/Documents/.profile"
echo "  yt-gui"
