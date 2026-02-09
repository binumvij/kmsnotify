#!/bin/bash

# Quick Test Deployment Script
# Run this on your server for instant testing deployment

set -e

echo "🧪 KMS Notifier - Quick Test Deployment"
echo "========================================"
echo ""

# Get server IP
SERVER_IP=$(curl -s ifconfig.me)
echo "📍 Server IP: $SERVER_IP"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "🐳 Installing Docker..."
    curl -fsSL https://get.docker.com | sh
    apt install docker-compose -y
    echo "✅ Docker installed"
else
    echo "✅ Docker already installed"
fi

# Configure firewall
echo ""
echo "🔥 Configuring firewall..."
ufw --force enable
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 8000/tcp
echo "✅ Firewall configured"

# Check if we're in the project directory
if [ ! -f "docker-compose.yml" ]; then
    echo ""
    echo "❌ Error: docker-compose.yml not found"
    echo "Please run this script from the kmsnotify directory"
    echo ""
    echo "If you haven't uploaded the code yet:"
    echo "  git clone YOUR_REPO_URL kmsnotify"
    echo "  cd kmsnotify"
    echo "  ./deploy-test.sh"
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f "backend/.env" ]; then
    echo ""
    echo "📝 Creating environment file..."
    cp backend/.env.example backend/.env
    
    # Update FRONTEND_URL with server IP
    sed -i "s|FRONTEND_URL=http://localhost|FRONTEND_URL=http://$SERVER_IP|g" backend/.env
    
    # Update CORS to allow server IP
    sed -i "s|CORS_ALLOWED_ORIGINS=.*|CORS_ALLOWED_ORIGINS=http://localhost,http://$SERVER_IP|g" backend/.env
    
    echo "✅ Environment file created"
else
    echo ""
    echo "✅ Environment file already exists"
fi

# Stop any existing containers
echo ""
echo "🛑 Stopping existing containers..."
docker-compose down 2>/dev/null || true

# Start containers
echo ""
echo "🚀 Starting application..."
docker-compose up -d --build

# Wait for services to start
echo ""
echo "⏳ Waiting for services to start..."
sleep 10

# Check container status
echo ""
echo "📊 Container Status:"
docker-compose ps

# Show logs
echo ""
echo "📝 Recent logs:"
docker-compose logs --tail=20

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🌐 Access your application:"
echo "   Frontend:  http://$SERVER_IP"
echo "   API Docs:  http://$SERVER_IP:8000/api/docs"
echo "   Admin:     http://$SERVER_IP:8000/admin/"
echo ""
echo "📊 View logs:"
echo "   docker-compose logs -f"
echo ""
echo "🔄 Restart:"
echo "   docker-compose restart"
echo ""
echo "🛑 Stop:"
echo "   docker-compose down"
echo ""
echo "🎉 Happy testing!"
