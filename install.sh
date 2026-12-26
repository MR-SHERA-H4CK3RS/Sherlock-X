#!/data/data/com.termux/files/usr/bin/bash
set -e
echo "[SHERLOCK-X] Updating package lists..."
pkg update -y
pkg install -y python
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
chmod +x main.py
echo
echo "Installation complete."
echo "Run: python main.py"
