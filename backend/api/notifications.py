from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)

def send_daily_log_reminder(user):
    """
    Sends a daily reminder email to the user to log their vehicle kms.
    """
    if not user.email:
        logger.warning(f"Cannot send reminder to user {user.username}: No email address")
        return False

    subject = "Daily Reminder: Log Your Vehicle Odometer"
    login_url = f"{settings.FRONTEND_URL}/login"
    
    # Simple HTML content
    html_message = f"""
    <html>
        <body>
            <h2>Good Morning, {user.first_name or user.username}!</h2>
            <p>It's 9:00 AM! Time to update your vehicle's odometer reading.</p>
            <p>Keeping your logs updated ensures accurate maintenance reminders.</p>
            <p>
                <a href="{login_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                    Log Odometer Now
                </a>
            </p>
            <p>Or visit: {login_url}</p>
            <br>
            <p>Best regards,<br>KMS Notify Team</p>
        </body>
    </html>
    """
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Daily reminder sent to {user.email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send daily reminder to {user.email}: {str(e)}")
        return False

def send_maintenance_alert(user, vehicle, reminder, status):
    """
    Sends a maintenance alert email when a vehicle is nearing or overdue for maintenance.
    status: 'OVERDUE' or 'NEARING'
    """
    if not user.email:
        return False

    if status == 'OVERDUE':
        subject = f"URGENT: Maintenance Overdue for {vehicle.name}"
        color = "#FF0000" # Red
        status_text = "OVERDUE"
    else:
        subject = f"Maintenance Reminder for {vehicle.name}"
        color = "#FFA500" # Orange
        status_text = "DUE SOON"

    dashboard_url = f"{settings.FRONTEND_URL}/dashboard"
    
    kms_left = reminder.next_due_km - vehicle.current_odometer
    
    html_message = f"""
    <html>
        <body>
            <h2>Maintenance Alert: {vehicle.name}</h2>
            <p>The following maintenance task is <strong style="color: {color}">{status_text}</strong>:</p>
            
            <div style="border: 1px solid #ddd; padding: 15px; border-radius: 5px; background-color: #f9f9f9;">
                <h3>{reminder.name}</h3>
                <p><strong>Current Odometer:</strong> {vehicle.current_odometer} km</p>
                <p><strong>Next Due:</strong> {reminder.next_due_km} km</p>
                <p><strong>Status:</strong> {abs(kms_left)} km {'overdue' if kms_left < 0 else 'remaining'}</p>
            </div>
            
            <p>Please schedule this maintenance as soon as possible to keep your vehicle in top condition.</p>
            
            <p>
                <a href="{dashboard_url}" style="background-color: {color}; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                    View Dashboard
                </a>
            </p>
            <br>
            <p>Best regards,<br>KMS Notify Team</p>
        </body>
    </html>
    """
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(f"Maintenance alert sent to {user.email} for {vehicle.name}")
        return True
    except Exception as e:
        logger.error(f"Failed to send maintenance alert to {user.email}: {str(e)}")
        return False
