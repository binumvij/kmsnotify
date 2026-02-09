#!/bin/bash

# One-Command Server Setup Script
# This script sets up everything needed on a fresh Ubuntu server

set -e

echo "🚀 KMS Notifier - Server Setup"
echo "================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run as root (use: sudo su)"
    exit 1
fi

echo "📦 Installing system updates..."
apt update && apt upgrade -y

echo ""
echo "🐳 Installing Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    echo "✅ Docker installed"
else
    echo "✅ Docker already installed"
fi

echo ""
echo "🐳 Installing Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    apt install docker-compose -y
    echo "✅ Docker Compose installed"
else
    echo "✅ Docker Compose already installed"
fi

echo ""
echo "🔥 Configuring firewall..."
ufw --force enable
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
echo "✅ Firewall configured"

echo ""
echo "🔒 Installing Fail2Ban (security)..."
apt install fail2ban -y
systemctl enable fail2ban
systemctl start fail2ban
echo "✅ Fail2Ban installed"

echo ""
echo "📦 Installing useful tools..."
apt install -y git curl wget nano htop unattended-upgrades
echo "✅ Tools installed"

echo ""
echo "🔄 Setting up automatic security updates..."
dpkg-reconfigure -plow unattended-upgrades
echo "✅ Auto-updates configured"

echo ""
echo "📁 Creating project directory..."
mkdir -p /root/kmsnotify
mkdir -p /root/backups
echo "✅ Directories created"

echo ""
echo "✅ Server setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Clone your repository:"
echo "      cd /root && git clone YOUR_REPO_URL kmsnotify"
echo ""
echo "   2. Or upload your code:"
echo "      scp -r ./kmsnotify root@YOUR_SERVER_IP:/root/"
echo ""
echo "   3. Get SSL certificate:"
echo "      cd /root/kmsnotify"
echo "      chmod +x init-ssl.sh"
echo "      ./init-ssl.sh yourdomain.com your-email@example.com"
echo ""
echo "   4. Deploy:"
echo "      ./deploy.sh"
echo ""
echo "🎉 Your server is ready!"
