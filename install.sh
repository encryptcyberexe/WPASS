#!/bin/bash

# WPASS Installation Script
# Run this script as root to install all dependencies

echo "=========================================="
echo "WPASS - WiFi Pentest Automation Suite"
echo "Installation Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "[!] Please run as root (sudo ./install.sh)"
    exit 1
fi

echo "[*] Updating package lists..."
apt update

echo ""
echo "[*] Installing system dependencies..."
apt install -y python3 python3-pip aircrack-ng hostapd dnsmasq apache2 php

echo ""
echo "[*] Installing Python dependencies..."
pip3 install -r requirements.txt

echo ""
echo "[*] Setting up directories..."
mkdir -p logs
chmod 755 logs

echo ""
echo "[*] Setting up Apache configuration..."
# Enable necessary Apache modules
a2enmod rewrite
a2enmod php

# Restart Apache
systemctl restart apache2

echo ""
echo "[*] Making wpass.py executable..."
chmod +x wpass.py

echo ""
echo "=========================================="
echo "[✓] Installation completed successfully!"
echo "=========================================="
echo ""
echo "Usage:"
echo "  Automated mode:  sudo python3 wpass.py --auto"
echo "  Manual mode:     sudo python3 wpass.py --manual"
echo "  Scan only:       sudo python3 wpass.py --scan-only"
echo ""
echo "⚠️  WARNING: Use only on authorized networks!"
echo "=========================================="
