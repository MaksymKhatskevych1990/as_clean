from django.db import migrations, models


def set_legal_urls(apps, schema_editor):
    SiteChrome = apps.get_model('cms', 'SiteChrome')
    chrome = SiteChrome.objects.filter(pk=1).first()
    if chrome is None:
        return
    fields = []
    if not chrome.privacy_url or chrome.privacy_url == '#':
        chrome.privacy_url = '/konfidentsiinist/'
        fields.append('privacy_url')
    if not chrome.terms_url or chrome.terms_url == '#':
        chrome.terms_url = '/umovy/'
        fields.append('terms_url')
    if fields:
        chrome.save(update_fields=fields)


class Migration(migrations.Migration):

    dependencies = [
        ('cms', '0009_alter_advantage_options_alter_bookingsection_options_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='sitechrome',
            name='privacy_url',
            field=models.CharField(
                blank=True,
                default='/konfidentsiinist/',
                max_length=255,
                verbose_name='URL конфіденційності',
            ),
        ),
        migrations.AlterField(
            model_name='sitechrome',
            name='terms_url',
            field=models.CharField(
                blank=True,
                default='/umovy/',
                max_length=255,
                verbose_name='URL умов',
            ),
        ),
        migrations.RunPython(set_legal_urls, migrations.RunPython.noop),
    ]
