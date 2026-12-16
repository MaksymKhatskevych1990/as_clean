import html
import json
import re
from functools import lru_cache

from django.conf import settings
from django.http import HttpResponse


def _pages_path():
    return settings.BASE_DIR.parent / 'clean' / 'src' / 'data' / 'pages.json'


@lru_cache(maxsize=1)
def _cached_pages(mtime):
    return json.loads(_pages_path().read_text(encoding='utf-8'))


def pages():
    path = _pages_path()
    return _cached_pages(path.stat().st_mtime)


def services():
    return pages()['services']


def legal_pages():
    return pages()['legal']


def service_by_slug(slug):
    return next((page for page in services() if page['slug'] == slug), None)


def legal_by_slug(slug):
    return next((page for page in legal_pages() if page['slug'] == slug), None)


def service_slug(title):
    for page in services():
        if page['serviceName'] == title:
            return page['slug']
    return None


def absolute_url(path):
    if not path:
        return ''
    if path.startswith('http://') or path.startswith('https://'):
        return path
    return f"{settings.SITE_URL.rstrip('/')}/{path.lstrip('/')}"


def _text(value):
    return html.escape(str(value or ''))


def _attr(value):
    return html.escape(str(value or ''), quote=True)


def _replace_meta(source, pattern, replacement):
    return re.sub(pattern, lambda _match: replacement, source, count=1, flags=re.IGNORECASE)


def _apply_meta(source, pairs):
    for pattern, replacement in pairs:
        source = _replace_meta(source, pattern, replacement)
    return source


def _offer(page, canonical):
    offer = {
        '@type': 'Offer',
        'priceCurrency': 'UAH',
        'description': page['price'],
        'url': canonical,
    }
    if page.get('priceAmount') is not None:
        offer['price'] = page['priceAmount']
        if page.get('priceUnit'):
            offer['unitText'] = page['priceUnit']
    return offer


def _area_served():
    return [
        {'@type': 'City', 'name': 'Дніпро'},
        {'@type': 'AdministrativeArea', 'name': 'Дніпропетровська область'},
    ]


def service_html(dist, page):
    source = (dist / 'index.html').read_text(encoding='utf-8')
    slug = page['slug']
    canonical = f"{settings.SITE_URL.rstrip('/')}/{slug}/"
    image = absolute_url(page['image'])
    title = _attr(page['title'])
    description = _attr(page['description'])
    canonical_attr = _attr(canonical)
    image_attr = _attr(image)
    source = _apply_meta(source, (
        (r'<title>.*?</title>', f'<title>{title}</title>'),
        (r'<meta name="description"[^>]*>', f'<meta name="description" content="{description}" />'),
        (r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{canonical_attr}" />'),
        (r'<link rel="preload" as="image"[^>]*>', f'<link rel="preload" as="image" fetchpriority="high" href="{image_attr}" />'),
        (r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{title}" />'),
        (r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="{description}" />'),
        (r'<meta property="og:image"[^>]*>', f'<meta property="og:image" content="{image_attr}" />'),
        (r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{canonical_attr}" />'),
        (r'<meta name="twitter:title"[^>]*>', f'<meta name="twitter:title" content="{title}" />'),
        (r'<meta name="twitter:description"[^>]*>', f'<meta name="twitter:description" content="{description}" />'),
        (r'<meta name="twitter:image"[^>]*>', f'<meta name="twitter:image" content="{image_attr}" />'),
    ))
    home = f"{settings.SITE_URL.rstrip('/')}/"
    schema = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'Service',
                '@id': f'{canonical}#service',
                'name': page['heading'],
                'description': page['description'],
                'image': image,
                'areaServed': _area_served(),
                'provider': {
                    '@type': 'HouseCleaner',
                    '@id': f'{home}#business',
                    'name': 'AS clean',
                    'url': home,
                    'telephone': '+380635429553',
                },
                'offers': _offer(page, canonical),
            },
            {
                '@type': 'FAQPage',
                '@id': f'{canonical}#faq',
                'mainEntity': [
                    {
                        '@type': 'Question',
                        'name': item['question'],
                        'acceptedAnswer': {'@type': 'Answer', 'text': item['answer']},
                    }
                    for item in page.get('faq') or []
                ],
            },
        ],
    }
    source = source.replace(
        '</head>',
        f'<script type="application/ld+json" id="ld-service-static">{json.dumps(schema, ensure_ascii=False)}</script>\n</head>',
    )
    included = ''.join(f'<li>{_text(item)}</li>' for item in page.get('included') or [])
    suitable = ''.join(f'<li>{_text(item)}</li>' for item in page.get('suitableFor') or [])
    faq = ''.join(
        f'<section><h3>{_text(item["question"])}</h3><p>{_text(item["answer"])}</p></section>'
        for item in page.get('faq') or []
    )
    related = ''.join(
        f'<a href="/{other["slug"]}/">{_text(other["serviceName"])}</a>'
        for other in services()
        if other['slug'] != slug
    )
    initial = (
        '<div id="root"><main><article>'
        f'<nav><a href="/">Головна</a> / {_text(page["serviceName"])}</nav>'
        f'<p>{_text(page.get("eyebrow"))}</p>'
        f'<h1>{_text(page["heading"])}</h1>'
        f'<p>{_text(page["lead"])}</p>'
        f'<p>{_text(page["price"])}</p>'
        f'<h2>Що входить</h2><ul>{included}</ul>'
        f'<h2>Коли замовляють</h2><ul>{suitable}</ul>'
        f'<h2>Питання про послугу</h2>{faq}'
        f'<nav>{related}</nav>'
        '</article></main></div>'
    )
    source = source.replace('<div id="root"></div>', initial)
    return HttpResponse(source, content_type='text/html; charset=utf-8')


def legal_html(dist, page):
    source = (dist / 'index.html').read_text(encoding='utf-8')
    canonical = f"{settings.SITE_URL.rstrip('/')}/{page['slug']}/"
    title = _attr(page['title'])
    description = _attr(page['description'])
    canonical_attr = _attr(canonical)
    source = _apply_meta(source, (
        (r'<title>.*?</title>', f'<title>{title}</title>'),
        (r'<meta name="description"[^>]*>', f'<meta name="description" content="{description}" />'),
        (r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{canonical_attr}" />'),
        (r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{title}" />'),
        (r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="{description}" />'),
        (r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{canonical_attr}" />'),
        (r'<meta name="twitter:title"[^>]*>', f'<meta name="twitter:title" content="{title}" />'),
        (r'<meta name="twitter:description"[^>]*>', f'<meta name="twitter:description" content="{description}" />'),
    ))
    sections = ''.join(
        f'<section><h2>{_text(section["heading"])}</h2>'
        + ''.join(f'<p>{_text(paragraph)}</p>' for paragraph in section['paragraphs'])
        + '</section>'
        for section in page['sections']
    )
    initial = (
        '<div id="root"><main><article>'
        f'<nav><a href="/">Головна</a> / {_text(page["heading"])}</nav>'
        f'<h1>{_text(page["heading"])}</h1>{sections}'
        '</article></main></div>'
    )
    source = source.replace('<div id="root"></div>', initial)
    return HttpResponse(source, content_type='text/html; charset=utf-8')


def sitemap_pages():
    from django.utils import timezone

    from .models import ContentStamp

    base = settings.SITE_URL.rstrip('/')
    home_stamp = ContentStamp.updated()
    home_date = timezone.localtime(home_stamp).date().isoformat() if home_stamp else None
    rows = [(f'{base}/', home_date)]
    rows.extend((f'{base}/{page["slug"]}/', page['updated']) for page in services())
    rows.extend((f'{base}/{page["slug"]}/', page['updated']) for page in legal_pages())
    return rows
