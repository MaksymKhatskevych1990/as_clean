import html
import mimetypes
import re
from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, HttpResponse, HttpResponsePermanentRedirect
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

from cms.public_pages import legal_by_slug, legal_html, service_by_slug, service_html, service_slug

admin.site.site_header = 'AS clean'
admin.site.site_title = 'Адмінка'
admin.site.index_title = 'Контент сайту'

_SCRIPT_TYPES = {
    '.js': 'text/javascript',
    '.mjs': 'text/javascript',
    '.css': 'text/css',
}


def robots_txt(request):
    sitemap = f'{settings.SITE_URL}/sitemap.xml'
    body = (
        'User-agent: *\n'
        'Allow: /\n'
        'Disallow: /as_admin/\n'
        'Disallow: /api/\n'
        '\n'
        f'Sitemap: {sitemap}\n'
    )
    return HttpResponse(body, content_type='text/plain; charset=utf-8')


def sitemap_xml(request):
    from cms.public_pages import sitemap_pages

    entries = '\n'.join(
        '  <url>\n'
        f'    <loc>{html.escape(url)}</loc>\n'
        + (f'    <lastmod>{updated}</lastmod>\n' if updated else '')
        + '  </url>'
        for url, updated in sitemap_pages()
    )
    body = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n'
    return HttpResponse(body, content_type='application/xml; charset=utf-8')




def _replace_meta(source, pattern, replacement):
    return re.sub(pattern, lambda _match: replacement, source, count=1, flags=re.IGNORECASE)


def _text(value):
    return html.escape(str(value or ''))


def _attr(value):
    return html.escape(str(value or ''), quote=True)


def _home_site(request):
    from cms.serializers import serialize_site

    return serialize_site(request)


def _home_meta(source, site):
    seo = site.get('seo') or {}
    fields = (
        ('title', r'<title>.*?</title>', lambda value: f'<title>{value}</title>'),
        ('description', r'<meta name="description"[^>]*>', lambda value: f'<meta name="description" content="{value}" />'),
        ('robots', r'<meta name="robots"[^>]*>', lambda value: f'<meta name="robots" content="{value}" />'),
        ('canonical', r'<link rel="canonical"[^>]*>', lambda value: f'<link rel="canonical" href="{value}" />'),
        ('og_title', r'<meta property="og:title"[^>]*>', lambda value: f'<meta property="og:title" content="{value}" />'),
        ('og_description', r'<meta property="og:description"[^>]*>', lambda value: f'<meta property="og:description" content="{value}" />'),
        ('og_image', r'<meta property="og:image"[^>]*>', lambda value: f'<meta property="og:image" content="{value}" />'),
        ('og_type', r'<meta property="og:type"[^>]*>', lambda value: f'<meta property="og:type" content="{value}" />'),
        ('og_locale', r'<meta property="og:locale"[^>]*>', lambda value: f'<meta property="og:locale" content="{value}" />'),
        ('canonical', r'<meta property="og:url"[^>]*>', lambda value: f'<meta property="og:url" content="{value}" />'),
        ('twitter_card', r'<meta name="twitter:card"[^>]*>', lambda value: f'<meta name="twitter:card" content="{value}" />'),
        ('twitter_title', r'<meta name="twitter:title"[^>]*>', lambda value: f'<meta name="twitter:title" content="{value}" />'),
        ('twitter_description', r'<meta name="twitter:description"[^>]*>', lambda value: f'<meta name="twitter:description" content="{value}" />'),
        ('twitter_image', r'<meta name="twitter:image"[^>]*>', lambda value: f'<meta name="twitter:image" content="{value}" />'),
    )
    for key, pattern, render in fields:
        raw = seo.get(key)
        if raw:
            source = _replace_meta(source, pattern, render(_attr(raw)))
    return source


def _home_markup(site):
    sections = site.get('sections') or {}
    header = site.get('header') or {}
    brand = f'{_text(header.get("brand_primary") or "AS")} <span>{_text(header.get("brand_accent") or "clean")}</span>'
    nav = ''.join(
        f'<a href="{_attr(item.get("href"))}">{_text(item.get("label"))}</a>'
        for item in header.get('nav') or []
        if item.get('href') and item.get('label')
    )
    parts = [
        '<div id="root">',
        '<style>',
        '.seo-home{position:fixed;inset:0;z-index:9999;overflow:auto;background:#f4f1ea;color:#071422;'
        'font-family:Manrope,Arial,sans-serif;-webkit-font-smoothing:antialiased}',
        '.seo-home *{box-sizing:border-box}.seo-home a{color:inherit}',
        '.seo-home-header{position:sticky;top:0;z-index:2;display:flex;align-items:center;justify-content:space-between;gap:24px;'
        'min-height:84px;padding:0 max(24px,calc((100vw - 1152px)/2));background:#fff;box-shadow:0 8px 24px rgba(7,20,34,.08)}',
        '.seo-home-brand{font-size:23px;font-weight:800;text-decoration:none}.seo-home-brand span{color:#2b6de0}',
        '.seo-home-nav{display:flex;flex-wrap:wrap;gap:16px;font-size:14px;font-weight:700}',
        '.seo-home-nav a{text-decoration:none}',
        '.seo-home-order{border-radius:999px;background:#f0b429;color:#071422;padding:13px 22px;font-weight:800;text-decoration:none}',
        '.seo-home-hero{background:#071422;color:#fff}',
        '.seo-home-wrap{max-width:1152px;margin:0 auto;padding:64px 24px}',
        '.seo-home-kicker{margin:0;color:#f0b429;font-size:12px;font-weight:800;letter-spacing:.2em;text-transform:uppercase}',
        '.seo-home h1{max-width:760px;margin:16px 0 0;font-size:clamp(40px,5vw,64px);line-height:1.05;letter-spacing:-.04em}',
        '.seo-home h2{margin:0;font-size:clamp(32px,4vw,48px);line-height:1.1;letter-spacing:-.03em}',
        '.seo-home-lead,.seo-home-copy{max-width:720px;margin:16px 0 0;font-size:18px;line-height:1.65}',
        '.seo-home-lead{color:rgba(255,255,255,.76)}',
        '.seo-home-cta{display:inline-block;margin-top:28px;border-radius:999px;background:#f0b429;color:#071422;padding:15px 24px;font-weight:800;text-decoration:none}',
        '.seo-home-section{padding:28px 0 8px}',
        '.seo-home article{margin-top:16px;padding:22px 24px;border-radius:24px;background:#fff}',
        '.seo-home h3{margin:0;font-size:24px} .seo-home h3 a{text-decoration:none}',
        '.seo-home-price{margin:10px 0 0;color:#2b6de0;font-size:20px;font-weight:800}',
        '.seo-home blockquote{margin:16px 0 0;padding:22px 24px;border-radius:24px;background:#fff}',
        '.seo-home blockquote p{margin:0;font-size:20px;line-height:1.5}',
        '.seo-home footer{margin-top:14px;font-size:14px;font-weight:700}',
        '@media(max-width:760px){.seo-home-header{min-height:70px;padding:12px 18px}.seo-home-nav{display:none}'
        '.seo-home-wrap{padding:40px 20px}.seo-home h1{font-size:40px}}',
        '</style>',
        '<div class="seo-home">',
        '<header class="seo-home-header">',
        f'<a class="seo-home-brand" href="/">{brand}</a>',
        f'<nav class="seo-home-nav" aria-label="Навігація">{nav}</nav>',
        f'<a class="seo-home-order" href="#booking">{_text(header.get("cta_text") or "Замовити прибирання")}</a>',
        '</header><main>',
    ]
    hero = site.get('hero') or {}
    if sections.get('hero') and hero.get('title'):
        eyebrow = f'<p class="seo-home-kicker">{_text(hero.get("eyebrow"))}</p>' if hero.get('eyebrow') else ''
        subtitle = f'<p class="seo-home-lead">{_text(hero.get("subtitle"))}</p>' if hero.get('subtitle') else ''
        parts.append(
            '<section class="seo-home-hero" id="hero"><div class="seo-home-wrap">'
            f'{eyebrow}<h1>{_text(hero.get("title"))}</h1>{subtitle}'
            f'<a class="seo-home-cta" href="{_attr(hero.get("primary_cta_href") or "#booking")}">'
            f'{_text(hero.get("primary_cta_text") or "Замовити прибирання")}</a>'
            '</div></section>'
        )
    services = site.get('services') or {}
    service_items = services.get('items') or []
    if sections.get('services') and service_items:
        cards = []
        for item in service_items:
            title = item.get('title') or ''
            slug = service_slug(title)
            title_html = f'<a href="/{slug}/">{_text(title)}</a>' if slug else _text(title)
            price = f'<p class="seo-home-price">{_text(item.get("price"))}</p>' if item.get('price') else ''
            cards.append(
                f'<article><h3>{title_html}</h3><p class="seo-home-copy">{_text(item.get("description"))}</p>{price}</article>'
            )
        parts.append(
            '<section class="seo-home-section" id="services"><div class="seo-home-wrap">'
            f'<h2>{_text(services.get("title") or "Послуги")}</h2>'
            f'<p class="seo-home-copy">{_text(services.get("subtitle"))}</p>'
            f'{"".join(cards)}</div></section>'
        )
    pricing = site.get('pricing') or {}
    plans = pricing.get('plans') or []
    if sections.get('pricing') and plans:
        cards = []
        for plan in plans:
            price = ' '.join(part for part in (plan.get('price'), plan.get('unit')) if part)
            features = ''.join(f'<li>{_text(feature)}</li>' for feature in plan.get('features') or [])
            feature_html = f'<ul>{features}</ul>' if features else ''
            cards.append(
                f'<article><h3>{_text(plan.get("name"))}</h3>'
                f'<p class="seo-home-price">{_text(price)}</p>'
                f'<p class="seo-home-copy">{_text(plan.get("description"))}</p>{feature_html}</article>'
            )
        parts.append(
            '<section class="seo-home-section" id="pricing"><div class="seo-home-wrap">'
            f'<h2>{_text(pricing.get("title") or "Ціни")}</h2>'
            f'<p class="seo-home-copy">{_text(pricing.get("subtitle"))}</p>'
            f'{"".join(cards)}</div></section>'
        )
    testimonials = site.get('testimonials') or {}
    reviews = testimonials.get('items') or []
    if sections.get('testimonials') and reviews:
        quotes = []
        for item in reviews:
            role = f', {_text(item.get("role"))}' if item.get('role') else ''
            quotes.append(
                '<blockquote>'
                f'<p>{_text(item.get("text"))}</p>'
                f'<footer>{_text(item.get("name"))}{role}</footer>'
                '</blockquote>'
            )
        parts.append(
            '<section class="seo-home-section" id="testimonials"><div class="seo-home-wrap">'
            f'<h2>{_text(testimonials.get("title") or "Відгуки")}</h2>'
            f'{"".join(quotes)}</div></section>'
        )
    faq = site.get('faq') or {}
    faq_items = faq.get('items') or []
    if sections.get('faq') and faq_items:
        answers = ''.join(
            f'<section><h3>{_text(item.get("question"))}</h3><p>{_text(item.get("answer"))}</p></section>'
            for item in faq_items
        )
        parts.append(
            '<section class="seo-home-section" id="faq"><div class="seo-home-wrap">'
            f'<h2>{_text(faq.get("title") or "Часті запитання")}</h2>{answers}</div></section>'
        )
    parts.append('</main></div></div>')
    return ''.join(parts)


def _home_html(request, dist):
    from django.db import DatabaseError

    source = (dist / 'index.html').read_text(encoding='utf-8')
    try:
        site = _home_site(request)
    except DatabaseError:
        site = None
    if site:
        source = _home_meta(source, site)
        initial = _home_markup(site)
    else:
        initial = (
            '<div id="root"><main><h1>Прибирання квартир у Дніпрі</h1>'
            '<p>Базове від 130 грн/м², генеральне від 160 грн/м², після ремонту від 200 грн/м². '
            'Хімчистка меблів від 2200 грн.</p></main></div>'
        )
    source = source.replace('<div id="root"></div>', initial)
    return HttpResponse(source, content_type='text/html; charset=utf-8')


def frontend(request, resource=''):
    dist = Path(settings.FRONTEND_DIST).resolve()
    relative = resource.lstrip('/')
    if relative:
        candidate = (dist / relative).resolve()
        try:
            candidate.relative_to(dist)
        except ValueError:
            candidate = None
        if candidate and candidate.is_file():
            content_type = _SCRIPT_TYPES.get(candidate.suffix)
            if not content_type:
                content_type, _encoding = mimetypes.guess_type(candidate.name)
            return FileResponse(candidate.open('rb'), content_type=content_type or 'application/octet-stream')
    if not relative:
        return _home_html(request, dist)
    slug = relative.rstrip('/')
    service_page = service_by_slug(slug)
    legal_page = legal_by_slug(slug)
    if service_page or legal_page:
        if not relative.endswith('/'):
            return HttpResponsePermanentRedirect(f'/{slug}/')
        if legal_page:
            return legal_html(dist, legal_page)
        return service_html(dist, service_page)
    return HttpResponse(
        '<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Сторінку не знайдено | AS clean</title>'
        '</head><body><main><h1>Сторінку не знайдено</h1><p><a href="/">Повернутися на головну</a></p></main></body></html>',
        status=404,
        content_type='text/html; charset=utf-8',
    )


urlpatterns = [
    path('as_admin', RedirectView.as_view(url='/as_admin/', permanent=False)),
    path('as_admin/', admin.site.urls),
    path('api/', include('cms.urls')),
    path('robots.txt', robots_txt),
    path('sitemap.xml', sitemap_xml),
]

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

if settings.FRONTEND_DIST.exists():
    urlpatterns += [
        re_path(r'^(?P<resource>.*)$', frontend),
    ]
