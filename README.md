# KMS Notify

A vehicle maintenance tracker app with smart reminders and odometer tracking.

## 🚀 Quick Links

- **[🏠 Run on Your PC](./RUN_LOCALLY.md)** - Use your Windows PC as a server (2 minutes)
- **[🌐 Access from Internet](./INTERNET_ACCESS.md)** - Make your local PC accessible online
- **[🧪 Test on Server (No Domain)](./TEST_DEPLOY.md)** - Deploy for testing in 2 steps (10 minutes)
- **[Deploy to Production](./DEPLOY_SIMPLE.md)** - Make your app public with HTTPS
- **[Deployment Cheat Sheet](./CHEAT_SHEET.md)** - Quick reference for common commands
- **[Detailed Deployment Guide](./SERVER_DEPLOYMENT.md)** - Complete server setup guide



## Tech Stack
- **Backend**: Django + Django Ninja (Python)
- **Frontend**: React + Vite + Tailwind CSS (Node.js)
- **Database**: SQLite (Default)
- **Deployment**: Docker + Nginx + Let's Encrypt SSL

## 🏃 Local Development

### Backend
1. Navigate to `backend/`
2. Create venv: `python -m venv venv`
3. Activate venv: `.\\venv\\Scripts\\activate`
4. Install deps: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
6. Start server: `python manage.py runserver`
   - API Docs: http://localhost:8000/api/docs

### Frontend
1. Navigate to `frontend/`
2. Install deps: `npm install`
3. Start dev server: `npm run dev`
4. Open App: http://localhost:5173

### Docker (Local)
```bash
docker-compose up -d
```
- Frontend: http://localhost
- Backend API: http://localhost:8000/api/docs

## 🌐 Production Deployment

### Quick Deploy (30 minutes)

1. **Get a server** (~$6/month) - [DigitalOcean](https://www.digitalocean.com/), [Linode](https://www.linode.com/), or [Hetzner](https://www.hetzner.com/)
2. **Get a domain** (~$10/year) - [Namecheap](https://www.namecheap.com/) or [Porkbun](https://porkbun.com/)
3. **Deploy:**
   ```bash
   # On your server
   git clone YOUR_REPO_URL kmsnotify
   cd kmsnotify
   ./init-ssl.sh yourdomain.com your-email@example.com
   ./deploy.sh
   ```

**See [DEPLOY_SIMPLE.md](./DEPLOY_SIMPLE.md) for detailed step-by-step instructions.**

### Deployment Guides

- **[DEPLOY_SIMPLE.md](./DEPLOY_SIMPLE.md)** - Simple guide for beginners (recommended)
- **[SERVER_DEPLOYMENT.md](./SERVER_DEPLOYMENT.md)** - Complete deployment guide with all details
- **[PRODUCTION_DEPLOYMENT_GUIDE.md](./PRODUCTION_DEPLOYMENT_GUIDE.md)** - Advanced production setup
- **[CHEAT_SHEET.md](./CHEAT_SHEET.md)** - Quick reference for commands

## ✨ Features
- **My Garage**: Track multiple vehicles
- **Smart Reminders**: Set maintenance intervals (e.g. Oil Change every 3000km)
- **Odometer Logs**: Update your mileage and get notified when maintenance is due
- **User Authentication**: Secure login with JWT tokens
- **Password Reset**: Email-based password recovery
- **Responsive Design**: Works on desktop, tablet, and mobile

## 📊 Architecture

```
Internet (HTTPS)
    ↓
Nginx (SSL Termination + Reverse Proxy)
    ↓
    ├─→ React Frontend (Static Files)
    └─→ Django Backend (REST API)
```

## 🔐 Security Features

- ✅ HTTPS/SSL encryption (Let's Encrypt)
- ✅ JWT-based authentication
- ✅ CORS protection
- ✅ Rate limiting
- ✅ Security headers (HSTS, XSS protection)
- ✅ Automatic SSL certificate renewal

## 📝 API Documentation

Once the backend is running, visit:
- **Local:** http://localhost:8000/api/docs
- **Production:** https://yourdomain.com/api/docs

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - feel free to use this project for your own purposes.

## 🆘 Support

- **Issues:** Open an issue on GitHub
- **Deployment Help:** See [DEPLOY_SIMPLE.md](./DEPLOY_SIMPLE.md)
- **Troubleshooting:** Check [CHEAT_SHEET.md](./CHEAT_SHEET.md)
