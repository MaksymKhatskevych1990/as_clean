from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.db import migrations

_MARKER = ('48.4647', '35.0462')


def _without_office_marker(url):
    if not url or 'marker=' not in url:
        return url
    parts = urlsplit(url)
    query = []
    changed = False
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if key == 'marker' and tuple(value.split(',')) == _MARKER:
            changed = True
            continue
        query.append((key, value))
    if not changed:
        return url
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))


def remove_office_marker(apps, schema_editor):
    ContactSection = apps.get_model('cms', 'ContactSection')
    for section in ContactSection.objects.all():
        cleaned = _without_office_marker(section.map_embed_url)
        if cleaned != section.map_embed_url:
            section.map_embed_url = cleaned
            section.save(update_fields=['map_embed_url'])


class Migration(migrations.Migration):

    dependencies = [
        ('cms', '0010_legal_page_urls'),
    ]

    operations = [
        migrations.RunPython(remove_office_marker, migrations.RunPython.noop),
    ]
