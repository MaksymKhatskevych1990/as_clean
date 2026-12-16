import re

from django.db import migrations

_CHEMICAL_PRICES = {'', 'від 250 грн', 'від 250', 'від 1000 грн', 'від 1 000 грн', 'від 1000'}
_FAKE_REVIEWS = ('Олена Коваленко', 'Андрій Мельник', 'Марія Шевченко', 'Ігор Бондаренко')
_OG = 'https://asclean.dp.ua/og.png'


def _chemical_price(text):
    if not text:
        return text

    def fix(part):
        if 'мебл' not in part.lower():
            return part
        return part.replace('від 1 000 грн', 'від 2200 грн').replace('від 1000 грн', 'від 2200 грн')

    return ''.join(fix(part) for part in re.split(r'(?<=[.!?])\s*', text))


def _clear_stock(value):
    if value and 'images.unsplash.com' in value:
        return ''
    return value


def align_public_copy(apps, schema_editor):
    Service = apps.get_model('cms', 'Service')
    for item in Service.objects.filter(title='Хімчистка меблів'):
        if item.price.strip() in _CHEMICAL_PRICES:
            item.price = 'від 2200 грн'
        item.image_url = _clear_stock(item.image_url)
        item.save(update_fields=['price', 'image_url'])

    for item in Service.objects.exclude(title='Хімчистка меблів'):
        cleaned = _clear_stock(item.image_url)
        if cleaned != item.image_url:
            item.image_url = cleaned
            item.save(update_fields=['image_url'])

    FAQItem = apps.get_model('cms', 'FAQItem')
    for item in FAQItem.objects.all():
        answer = _chemical_price(item.answer)
        if answer != item.answer:
            item.answer = answer
            item.save(update_fields=['answer'])

    SeoSettings = apps.get_model('cms', 'SeoSettings')
    for seo in SeoSettings.objects.all():
        changed = []
        for field in ('meta_description', 'og_description', 'twitter_description'):
            updated = _chemical_price(getattr(seo, field))
            if updated != getattr(seo, field):
                setattr(seo, field, updated)
                changed.append(field)
        if 'images.unsplash.com' in (seo.og_image_url or ''):
            seo.og_image_url = _OG
            changed.append('og_image_url')
        if 'images.unsplash.com' in (seo.twitter_image_url or ''):
            seo.twitter_image_url = _OG
            changed.append('twitter_image_url')
        if changed:
            seo.save(update_fields=changed)

    apps.get_model('cms', 'Testimonial').objects.filter(name__in=_FAKE_REVIEWS).delete()

    PortfolioItem = apps.get_model('cms', 'PortfolioItem')
    for item in PortfolioItem.objects.all():
        title = item.title.replace('рестарану', 'ресторану')
        before = _clear_stock(item.before_image_url)
        after = _clear_stock(item.after_image_url)
        if title != item.title or before != item.before_image_url or after != item.after_image_url:
            item.title = title
            item.before_image_url = before
            item.after_image_url = after
            item.save(update_fields=['title', 'before_image_url', 'after_image_url'])

    Hero = apps.get_model('cms', 'Hero')
    for hero in Hero.objects.all():
        cleaned = _clear_stock(hero.image_url)
        if cleaned != hero.image_url:
            hero.image_url = cleaned
            hero.save(update_fields=['image_url'])

    VideoItem = apps.get_model('cms', 'VideoItem')
    for item in VideoItem.objects.all():
        cleaned = _clear_stock(item.thumbnail_url)
        if cleaned != item.thumbnail_url:
            item.thumbnail_url = cleaned
            item.save(update_fields=['thumbnail_url'])

    apps.get_model('cms', 'Statistic').objects.filter(value=5000, label='клієнтів').delete()
    apps.get_model('cms', 'Statistic').objects.filter(value=12000, label='виконаних замовлень').delete()
    apps.get_model('cms', 'Statistic').objects.filter(value=8, label='років досвіду').delete()
    apps.get_model('cms', 'Statistic').objects.filter(value=4.9, label='середня оцінка').delete()
    apps.get_model('cms', 'TrustBadge').objects.filter(text='Понад 5000 задоволених клієнтів').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('cms', '0012_content_stamp'),
    ]

    operations = [
        migrations.RunPython(align_public_copy, migrations.RunPython.noop),
    ]
