from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('performance', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(model_name='kpi', name='tasks_completed'),
        migrations.RemoveField(model_name='kpi', name='tasks_total'),

        migrations.AddField(
            model_name='kpi',
            name='productivity',
            field=models.FloatField(default=0.0, help_text='Tasks completed vs target (0–100)'),
        ),
        migrations.AddField(
            model_name='kpi',
            name='efficiency',
            field=models.FloatField(default=0.0, help_text='Output quality relative to time/resources (0–100)'),
        ),
        migrations.AddField(
            model_name='kpi',
            name='attendance_rate',
            field=models.FloatField(default=0.0, help_text='Attendance percentage (0–100); auto-filled if left 0'),
        ),
        migrations.AddField(
            model_name='kpi',
            name='quality_of_work',
            field=models.FloatField(default=0.0, help_text='Work quality score (0–100)'),
        ),
        migrations.AddField(
            model_name='kpi',
            name='team_collaboration',
            field=models.FloatField(default=0.0, help_text='Collaboration / teamwork score (0–100)'),
        ),
        migrations.AddField(
            model_name='kpi',
            name='safety_compliance',
            field=models.FloatField(default=0.0, help_text='Safety rule adherence (0–100)'),
        ),
        migrations.AlterField(
            model_name='kpi',
            name='kpi_score',
            field=models.FloatField(default=0.0, help_text='Auto-computed weighted average of the 6 KPI metrics'),
        ),
    ]