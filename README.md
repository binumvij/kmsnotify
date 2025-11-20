# KMS Notify

A vehicle maintenance tracker app.

## Tech Stack
- **Backend**: Django + Django Ninja (Python)
- **Frontend**: React + Vite + Tailwind CSS (Node.js)
- **Database**: SQLite (Default)

## Setup & Run

### Backend
1. Navigate to `backend/`
2. Create venv: `python -m venv venv`
3. Activate venv: `.\venv\Scripts\activate`
4. Install deps: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
6. Start server: `python manage.py runserver`
   - API Docs: http://localhost:8000/api/docs

### Frontend
1. Navigate to `frontend/`
2. Install deps: `npm install`
3. Start dev server: `npm run dev`
4. Open App: http://localhost:5173

## Features
- **My Garage**: Track multiple vehicles.
- **Smart Reminders**: Set maintenance intervals (e.g. Oil Change every 3000km).
- **Odometer Logs**: Update your mileage and get notified when maintenance is due.
