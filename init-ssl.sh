#!/bin/bash

# SSL Certificate Initialization Script
# This script helps you obtain your first Let's Encrypt SSL certificate

set -e

echo "🔐 Let's Encrypt SSL Certificate Setup"
echo "======================================="
echo ""

# Check if domain is provided
if [ -z "$1" ]; then
    echo "❌ Error: Domain name required"
    echo "Usage: ./init-ssl.sh yourdomain.com your-email@example.com"
    exit 1
fi

if [ -z "$2" ]; then
    echo "❌ Error: Email address required"
    echo "Usage: ./init-ssl.sh yourdomain.com your-email@example.com"
    exit 1
fi

DOMAIN=$1
EMAIL=$2
WWW_DOMAIN="www.$DOMAIN"

echo "📋 Configuration:"
echo "   Domain: $DOMAIN"
echo "   WWW Domain: $WWW_DOMAIN"
echo "   Email: $EMAIL"
echo ""

# Create directories
echo "📁 Creating directories..."
mkdir -p certbot/conf
mkdir -p certbot/www

# Create initial nginx config
echo "📝 Creating initial Nginx configuration..."
cat > init-nginx.conf <<EOF
server {
    listen 80;
    server_name $DOMAIN $WWW_DOMAIN;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 200 'Let'\''s Encrypt verification server';
        add_header Content-Type text/plain;
    }
}
EOF

# Create docker-compose for initialization
echo "🐳 Creating Docker Compose configuration..."
cat > docker-compose.init.yml <<EOF
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./certbot/www:/var/www/certbot
      - ./init-nginx.conf:/etc/nginx/conf.d/default.conf
    networks:
      - init-network

  certbot:
    image: certbot/certbot
    volumes:
      - ./certbot/conf:/etc/letsencrypt
      - ./certbot/www:/var/www/certbot
    networks:
      - init-network

networks:
  init-network:
    driver: bridge
EOF

echo ""
echo "🚀 Starting Nginx..."
docker-compose -f docker-compose.init.yml up -d nginx

echo ""
echo "⏳ Waiting for Nginx to start..."
sleep 5

echo ""
echo "🔐 Requesting SSL certificate..."
docker-compose -f docker-compose.init.yml run --rm certbot \
    certonly --webroot \
    --webroot-path=/var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN \
    -d $WWW_DOMAIN

echo ""
echo "🧹 Cleaning up..."
docker-compose -f docker-compose.init.yml down
rm docker-compose.init.yml
rm init-nginx.conf

echo ""
echo "✅ SSL Certificate obtained successfully!"
echo ""
echo "📋 Next steps:"
echo "   1. Update frontend/nginx.prod.conf - Replace 'yourdomain.com' with '$DOMAIN'"
echo "   2. Update backend/.env with production settings"
echo "   3. Run: docker-compose -f docker-compose.prod.yml up -d"
echo ""
echo "🎉 Your application will be available at: https://$DOMAIN"
