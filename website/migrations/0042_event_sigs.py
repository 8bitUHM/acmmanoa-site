from django.db import migrations, models


def copy_sig_to_sigs(apps, schema_editor):
    Event = apps.get_model('website', 'Event')
    for event in Event.objects.exclude(sig__isnull=True):
        event.sigs.add(event.sig_id)


def copy_sigs_to_sig(apps, schema_editor):
    Event = apps.get_model('website', 'Event')
    for event in Event.objects.all():
        first = event.sigs.order_by('id').first()
        if first is not None:
            event.sig = first
            event.save(update_fields=['sig'])


class Migration(migrations.Migration):

    dependencies = [
        ('website', '0041_sigs_expanded_name'),
    ]

    operations = [
        # Free up the 'events' reverse name so the new many-to-many can use it
        migrations.AlterField(
            model_name='event',
            name='sig',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.deletion.SET_NULL, related_name='+', to='website.sigs'),
        ),
        migrations.AddField(
            model_name='event',
            name='sigs',
            field=models.ManyToManyField(blank=True, help_text='SIGs hosting this event. Leave empty for a general ACM event.', related_name='events', to='website.sigs', verbose_name='SIGs'),
        ),
        migrations.RunPython(copy_sig_to_sigs, copy_sigs_to_sig),
        migrations.RemoveField(
            model_name='event',
            name='sig',
        ),
    ]
