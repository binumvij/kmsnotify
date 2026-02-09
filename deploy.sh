#!/bin/bash

# Quick Deployment Script for Production
# This script deploys your application to production with SSL

set -e

echo "🚀 KMS Notifier Production Deployment"
echo "======================================"
echo ""

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Warning: backend/.env not found"
    echo "   Creating from .env.production template..."
    cp backend/.env.production backend/.env
    echo "   ⚠️  Please edit backend/.env with your actual values before continuing!"
    exit 1
fi

# Check if SSL certificates exist
if [ ! -d "certbot/conf/live" ]; then
    echo "❌ Error: SSL certificates not found"
    echo ""
    echo "Please run the SSL initialization script first:"
    echo "   ./init-ssl.sh yourdomain.com your-email@example.com"
    echo ""
    exit 1
fi

echo "📋 Pre-deployment checks..."
echo "   ✅ Environment file found"
echo "   ✅ SSL certificates found"
echo ""

# Pull latest images (if using registry)
echo "🐳 Pulling latest images..."
if docker-compose -f docker-compose.prod.yml config | grep -q "image:"; then
    docker-compose -f docker-compose.prod.yml pull || echo "   ℹ️  Using local builds"
fi

# Stop existing containers
echo ""
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose.prod.yml down

# Start new containers
echo ""
echo "🚀 Starting containers..."
docker-compose -f docker-compose.prod.yml up -d

# Wait for services to start
echo ""
echo "⏳ Waiting for services to start..."
sleep 10

# Check container status
echo ""
echo "📊 Container Status:"
docker-compose -f docker-compose.prod.yml ps

# Show logs
echo ""
echo "📝 Recent logs:"
docker-compose -f docker-compose.prod.yml logs --tail=20

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🌐 Your application should be available at:"
echo "   https://$(grep ALLOWED_HOSTS backend/.env | cut -d'=' -f2 | cut -d',' -f1)"
echo ""
echo "📊 Monitor logs with:"
echo "   docker-compose -f docker-compose.prod.yml logs -f"
echo ""
echo "🔄 To restart:"
echo "   docker-compose -f docker-compose.prod.yml restart"
echo ""
