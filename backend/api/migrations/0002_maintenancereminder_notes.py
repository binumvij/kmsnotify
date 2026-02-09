# Generated migration for adding notes field to MaintenanceReminder

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='maintenancereminder',
            name='notes',
            field=models.TextField(blank=True, default='', help_text='Notes for mechanic or reminders'),
        ),
    ]
