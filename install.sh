#!/bin/bash
# Installs mBot Studio on Linux Mint (run from inside the mbot-studio folder)
set -e
sudo apt-get update -qq
sudo apt-get install -y python3 python3-serial
sudo usermod -aG dialout "$USER"
DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.local/share/applications ~/Desktop
cat > ~/.local/share/applications/mbot-studio.desktop <<EOF
[Desktop Entry]
Type=Application
Name=mBot Studio
Comment=Block programming for mBot
Exec=python3 $DIR/mbot_studio.py
Icon=applications-science
Terminal=false
Categories=Education;
EOF
cp ~/.local/share/applications/mbot-studio.desktop ~/Desktop/ && chmod +x ~/Desktop/mbot-studio.desktop
echo "Done. Log out and back in once (USB permission), then open 'mBot Studio'."
