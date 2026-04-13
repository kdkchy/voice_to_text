from django.db import migrations, models
import django.db.models.deletion


def assign_legacy_sessions(apps, schema_editor):
    TranscriptionJob = apps.get_model('transcriptions', 'TranscriptionJob')
    TranscriptionSession = apps.get_model('transcriptions', 'TranscriptionSession')

    for job in TranscriptionJob.objects.all().iterator():
        session = TranscriptionSession.objects.create(
            browser_session_key=f'legacy-job-{job.pk}',
        )
        job.session = session
        job.take_number = job.take_number or 1
        job.save(update_fields=['session', 'take_number'])


class Migration(migrations.Migration):

    dependencies = [
        ('transcriptions', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='TranscriptionSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('browser_session_key', models.CharField(max_length=64, unique=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddField(
            model_name='transcriptionjob',
            name='session',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='jobs',
                to='transcriptions.transcriptionsession',
            ),
        ),
        migrations.AddField(
            model_name='transcriptionjob',
            name='take_number',
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.RunPython(assign_legacy_sessions, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='transcriptionjob',
            name='session',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='jobs',
                to='transcriptions.transcriptionsession',
            ),
        ),
    ]
