# Notification System Documentation

## Overview

The KMS Notify system includes a robust email notification system that handles:
1.  **Daily Reminders:** Sent at 9:00 AM IST to remind users to log their odometer readings.
2.  **Maintenance Alerts:** Sent when a vehicle is nearing or overdue for maintenance.

## Configuration

### Environment Variables

Configure the following in your `.env` file (or environment):

```bash
# Email Settings (Production)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=KMS Notify <noreply@kmsnotify.com>

# Frontend URL (for links in emails)
FRONTEND_URL=https://your-frontend-domain.com
```

**Development Mode:**
By default, `EMAIL_BACKEND` is set to `django.core.mail.backends.console.EmailBackend`, which prints emails to the terminal instead of sending them.

## Management Commands

The system uses Django management commands to trigger notifications.

### 1. Daily Reminders

Sends a reminder email to all active users to log their odometer reading.

**Command:**
```bash
python manage.py send_daily_reminders
```

**Scheduling (Cron):**
To run this daily at 9:00 AM IST (which is 03:30 UTC), add the following cron job:

```bash
# Run at 03:30 UTC (9:00 AM IST)
30 3 * * * cd /path/to/backend && /path/to/venv/bin/python manage.py send_daily_reminders >> /var/log/kmsnotify_daily.log 2>&1
```

### 2. Maintenance Checks

Checks all vehicles for maintenance tasks that are "Overdue" or "Nearing Due".

**Command:**
```bash
python manage.py check_maintenance --threshold 500
```

*   `--threshold`: (Optional) Distance in km to consider "nearing due". Default is 500km.

**Scheduling (Cron):**
Recommended to run this hourly or daily.

```bash
# Run every hour
0 * * * * cd /path/to/backend && /path/to/venv/bin/python manage.py check_maintenance >> /var/log/kmsnotify_maintenance.log 2>&1
```

## Email Templates

The email logic is located in `backend/api/notifications.py`. You can modify the HTML templates there to customize the look and feel of the emails.

### Daily Reminder Email
- **Subject:** Daily Reminder: Log Your Vehicle Odometer
- **Content:** Greeting, reminder message, and a direct link to the login page.

### Maintenance Alert Email
- **Subject:**
    - Overdue: `URGENT: Maintenance Overdue for {vehicle_name}` (Red)
    - Nearing: `Maintenance Reminder for {vehicle_name}` (Orange)
- **Content:** Vehicle details, maintenance task name, current odometer, next due km, and status (overdue by X km or X km remaining).
