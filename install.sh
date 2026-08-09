#!/usr/bin/env bash
set -e

echo "Installation de Clip History..."

sudo apt update
sudo apt install -y xclip wl-clipboard python3-gi gir1.2-gtk-3.0

INSTALL_DIR="$HOME/.local/share/clip-history-app"
mkdir -p "$INSTALL_DIR"
cp "$(dirname "$0")/clipd.py" "$(dirname "$0")/clip_picker.py" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/clipd.py" "$INSTALL_DIR/clip_picker.py"

AUTOSTART_DIR="$HOME/.config/autostart"
mkdir -p "$AUTOSTART_DIR"
cat > "$AUTOSTART_DIR/clip-history-daemon.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Clip History Daemon
Exec=python3 $INSTALL_DIR/clipd.py
X-GNOME-Autostart-enabled=true
NoDisplay=true
EOF

echo ""
echo "Installation terminée dans $INSTALL_DIR"
echo ""
echo "1. Démarre le démon maintenant (il démarrera seul aux prochaines connexions) :"
echo "   nohup python3 $INSTALL_DIR/clipd.py >/dev/null 2>&1 &"
echo ""
echo "2. Ouvre Paramètres > Clavier > Raccourcis personnalisés, et ajoute :"
echo "   Commande  : python3 $INSTALL_DIR/clip_picker.py"
echo "   Raccourci : Super+V (par exemple)"
echo ""
echo "Historique stocké dans : ~/.local/share/clip-history/history.db"
