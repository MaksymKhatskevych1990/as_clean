import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from cms.models import (
    Advantage,
    BookingSection,
    CleaningType,
    ContactCard,
    ContactSection,
    FAQItem,
    FAQSection,
    FooterService,
    Hero,
    NavLink,
    PortfolioCategory,
    PortfolioItem,
    PortfolioSection,
    PricingFeature,
    PricingPlan,
    PricingSection,
    PropertyType,
    SeoSettings,
    SectionVisibility,
    Service,
    ServicesSection,
    SiteChrome,
    SocialLink,
    Statistic,
    TelegramSettings,
    Testimonial,
    TestimonialsSection,
    TimeSlot,
    TrustBadge,
    VideoItem,
    VideosSection,
    WhyUsSection,
)

LIST_MODELS = [
    NavLink,
    FooterService,
    TrustBadge,
    Service,
    Advantage,
    Statistic,
    PortfolioItem,
    PortfolioCategory,
    VideoItem,
    PricingFeature,
    PricingPlan,
    Testimonial,
    FAQItem,
    PropertyType,
    CleaningType,
    TimeSlot,
    ContactCard,
    SocialLink,
]


class Command(BaseCommand):
    help = 'Заповнює адмінку поточним контентом лендингу'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Перезаписати списковий контент')

    def handle(self, *args, **options):
        if NavLink.objects.exists() and not options['reset']:
            self.stdout.write('Контент уже є. Для перезапису: python manage.py seed_site --reset')
            self._ensure_admin()
            return

        if options['reset']:
            for model in LIST_MODELS:
                model.objects.all().delete()

        self._seed_singletons()
        self._seed_lists()
        self._ensure_admin()
        self.stdout.write(self.style.SUCCESS('Контент сайту заповнено'))

    def _ensure_admin(self):
        user_model = get_user_model()
        if user_model.objects.filter(is_superuser=True).exists():
            return
        if os.getenv('DJANGO_DEBUG', '1') != '1':
            return
        user_model.objects.create_superuser('admin', 'admin@ac-clean.local', 'admin')
        self.stdout.write('Створено суперкористувача admin / admin')

    def _seed_singletons(self):
        SeoSettings.objects.update_or_create(
            pk=1,
            defaults={
                'meta_title': 'Прибирання квартир у Дніпрі від 130 грн/м² | AS clean',
                'meta_description': 'Прибирання квартир, будинків і офісів у Дніпрі: базове від 130 грн/м², генеральне від 160, після ремонту від 200. Хімчистка меблів від 2200 грн. Ціну фіксуємо до початку робіт.',
                'robots': 'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1',
                'canonical_url': 'https://asclean.dp.ua/',
                'og_title': 'Прибирання квартир у Дніпрі від 130 грн/м² | AS clean',
                'og_description': 'Квартири, будинки, офіси, після ремонту і хімчистка меблів у Дніпрі та області. Ціну називаємо до початку робіт.',
                'og_image_url': 'https://asclean.dp.ua/og.png',
                'og_type': 'website',
                'og_locale': 'uk_UA',
                'twitter_card': 'summary_large_image',
                'twitter_title': 'Прибирання квартир у Дніпрі від 130 грн/м² | AS clean',
                'twitter_description': 'Базове від 130 грн/м², генеральне від 160, після ремонту від 200. Хімчистка меблів від 2200 грн. Дніпро та область.',
                'twitter_image_url': 'https://asclean.dp.ua/og.png',
            },
        )
        SiteChrome.objects.update_or_create(
            pk=1,
            defaults={
                'brand_primary': 'AS',
                'brand_accent': 'clean',
                'header_cta_text': 'Замовити прибирання',
                'floating_button_text': 'Замовити',
                'footer_tagline': 'Прибираємо квартири, будинки та офіси в Дніпрі та області. Спокійно, акуратно, без зайвого формалізму.',
                'footer_nav_title': 'Навігація',
                'footer_services_title': 'Послуги',
                'copyright_name': 'AS clean',
                'privacy_label': 'Конфіденційність',
                'privacy_url': '/konfidentsiinist/',
                'terms_label': 'Умови',
                'terms_url': '/umovy/',
            },
        )
        SectionVisibility.objects.update_or_create(
            pk=1,
            defaults={
                'show_hero': True,
                'show_services': False,
                'show_why_us': False,
                'show_stats': False,
                'show_portfolio': False,
                'show_videos': False,
                'show_pricing': False,
                'show_testimonials': False,
                'show_faq': True,
                'show_booking': True,
                'show_contact': True,
            },
        )
        Hero.objects.update_or_create(
            pk=1,
            defaults={
                'eyebrow': 'Дніпро та область · з 2018 року',
                'title': 'Прибирання квартир у Дніпрі — без зайвого шуму',
                'subtitle': 'Будинки, офіси, прибирання після ремонту і хімчистка меблів. Базове від 130 грн/м² — ціну фіксуємо до початку робіт.',
                'primary_cta_text': 'Замовити прибирання',
                'primary_cta_href': '#booking',
                'secondary_cta_text': 'Подивитись роботи',
                'secondary_cta_href': '#portfolio',
                'image_url': '',
                'image_alt': 'Прибирання квартири у Дніпрі — чиста вітальня після роботи AS clean',
                'caption': '',
            },
        )
        ServicesSection.objects.update_or_create(pk=1, defaults={
            'title': 'Послуги',
            'subtitle': 'Прибирання квартир, будинків і офісів, генеральне, після ремонту та хімчистка меблів у Дніпрі й області.',
        })
        WhyUsSection.objects.update_or_create(pk=1, defaults={
            'title': 'Чому нас обирають',
            'subtitle': 'Невелика команда, зрозумілі правила і людяне спілкування — без «корпоративного» тону.',
        })
        PortfolioSection.objects.update_or_create(pk=1, defaults={
            'title': 'До і після',
            'subtitle': 'Перетягніть повзунок, щоб порівняти «до» та «після».',
            'all_category_label': 'Усі',
            'before_label': 'До',
            'after_label': 'Після',
        })
        VideosSection.objects.update_or_create(pk=1, defaults={'title': 'Як ми працюємо'})
        PricingSection.objects.update_or_create(pk=1, defaults={
            'title': 'Ціни',
            'subtitle': 'Кожна послуга рахується індивідуально. Мінімальне замовлення на прибирання — від 2 500 грн. Сушка меблів після хімчистки — у подарунок.',
        })
        TestimonialsSection.objects.update_or_create(pk=1, defaults={'title': 'Відгуки клієнтів'})
        FAQSection.objects.update_or_create(pk=1, defaults={'title': 'Часті запитання'})
        BookingSection.objects.update_or_create(pk=1, defaults={})
        ContactSection.objects.update_or_create(pk=1, defaults={
            'title': 'Контакти',
            'map_title': 'Карта AS clean у Дніпрі',
            'map_embed_url': 'https://www.openstreetmap.org/export/embed.html?bbox=34.98%2C48.43%2C35.10%2C48.50&layer=mapnik',
        })
        TelegramSettings.objects.update_or_create(pk=1, defaults={'is_enabled': False})

    def _seed_lists(self):
        for order, (href, label) in enumerate([
            ('#hero', 'Головна'),
            ('#services', 'Послуги'),
            ('#portfolio', 'До і після'),
            ('#pricing', 'Ціни'),
            ('#testimonials', 'Відгуки'),
            ('#about', 'Про компанію'),
            ('#contact', 'Контакти'),
        ]):
            NavLink.objects.create(order=order, href=href, label=label)

        for order, title in enumerate(['Генеральне прибирання', 'Після ремонту', 'Миття вікон', 'Хімчистка меблів']):
            FooterService.objects.create(order=order, title=title)

        for order, text in enumerate([
            'Гарантія якості',
            'Екологічні засоби',
            'Працюємо 7 днів на тиждень',
        ]):
            TrustBadge.objects.create(order=order, text=text)

        services = [
            ('Прибирання квартир', 'від 130 грн/м²', 'Прибирання квартир у Дніпрі будь-якої площі: від підтримуючого до підготовки перед заселенням.', ''),
            ('Прибирання будинків', 'від 130 грн/м²', 'Комплексний догляд за приватними будинками, садовими зонами та великими приміщеннями.', ''),
            ('Прибирання офісів', 'від 130 грн/м²', 'Підтримка чистоти робочого простору без перешкод для вашої команди та клієнтів.', ''),
            ('Генеральне прибирання', 'від 160 грн/м²', 'Глибоке очищення всіх поверхонь, важкодоступних зон і санвузлів до ідеального блиску.', ''),
            ('Після ремонту', 'від 200 грн/м²', 'Видалення будівельного пилу, слідів фарби та підготовка приміщення до заселення.', ''),
            ('Миття вікон', '', 'Без розводів і подряпин — професійне миття вікон, балконів та скляних фасадів.', ''),
            ('Хімчистка меблів', 'від 2200 грн', 'Оновлення диванів, крісел і матраців із використанням професійного обладнання.', ''),
            ('Прибирання Airbnb', 'від 130 грн/м²', 'Швидка підготовка апартаментів між заїздами гостей з контролем якості кожного обʼєкта.', ''),
        ]
        for order, (title, price, description, image_url) in enumerate(services):
            Service.objects.create(order=order, title=title, price=price, description=description, image_url=image_url)

        advantages = [
            ('Досвідчені фахівці', 'Команда з навчанням, перевіркою та стажем від 3 років.'),
            ('Сертифіковані засоби', 'Безпечна хімія для дітей, тварин і алергіків.'),
            ('Гарантія результату', 'Безкоштовне доопрацювання, якщо щось не влаштувало.'),
            ('Фіксована вартість', 'Ціна узгоджується до початку робіт без прихованих доплат.'),
            ('Швидкий виїзд', 'Можливе прибирання в день звернення по Дніпру та області.'),
            ('Онлайн-замовлення', 'Замовлення за 2 хвилини через форму або месенджер.'),
            ('Безпечна оплата', 'Готівка, картка або безготівковий розрахунок для бізнесу.'),
            ('Підтримка 24/7', 'Менеджер на звʼязку для зміни часу або термінових замовлень.'),
        ]
        for order, (title, description) in enumerate(advantages):
            Advantage.objects.create(order=order, title=title, description=description)

        categories = {}
        for order, name in enumerate(['Квартири', 'Офіси', 'Після ремонту', 'Будинки']):
            categories[name] = PortfolioCategory.objects.create(order=order, name=name)

        portfolio = [
            ('Квартири', 'Квартира 85 м², Соборний', '', ''),
            ('Офіси', 'Офіс IT-компанії, 240 м²', '', ''),
            ('Після ремонту', 'Квартира після ремонту, Лівобережний', '', ''),
            ('Будинки', 'Приватний будинок, Дніпровський район', '', ''),
            ('Квартири', 'Студія 42 м², центр', '', ''),
            ('Офіси', 'Коворкінг, 120 м²', '', ''),
        ]
        for order, (category, title, before, after) in enumerate(portfolio):
            PortfolioItem.objects.create(
                order=order,
                category=categories[category],
                title=title,
                before_image_url=before,
                after_image_url=after,
            )

        videos = [
            ('Як ми працюємо', 'Покроковий процес професійного прибирання', ''),
            ('Команда AS clean', 'Знайомство з нашими спеціалістами', ''),
            ('Відгук клієнта', 'Реальний досвід замовлення прибирання', ''),
        ]
        for order, (title, description, thumb) in enumerate(videos):
            VideoItem.objects.create(order=order, title=title, description=description, thumbnail_url=thumb)

        plans = [
            ('Базове прибирання', 'від 130', 'грн/м²', 'Підтримуюче прибирання квартир, будинків і офісів.', False, [
                'Розрахунок за площею', 'Мінімальне замовлення від 2 500 грн',
            ]),
            ('Генеральне прибирання', 'від 160', 'грн/м²', 'Глибоке очищення всіх поверхонь і важкодоступних зон.', True, [
                'Розрахунок за площею', 'Мінімальне замовлення від 2 500 грн',
            ]),
            ('Після ремонту', 'від 200', 'грн/м²', 'Видалення будівельного пилу та підготовка до заселення.', False, [
                'Розрахунок за площею', 'Мінімальне замовлення від 2 500 грн',
            ]),
            ('Матрац дитячий', 'від 1 000', 'грн/сторона', 'Хімчистка дитячого матраца.', False, [
                'Ціна за одну сторону', 'Сушка меблів у подарунок',
            ]),
            ('Матрац дорослий', 'від 1 300', 'грн/сторона', 'Хімчистка дорослого матраца.', False, [
                'Ціна за одну сторону', 'Сушка меблів у подарунок',
            ]),
            ('Диван стандарт', 'від 1 500', 'грн', 'Хімчистка стандартного дивана.', False, [
                'Сушка меблів у подарунок',
            ]),
            ('Стільці', 'від 250', 'грн', 'Хімчистка стільців.', False, [
                'Сушка меблів у подарунок',
            ]),
        ]
        for order, (name, price, unit, description, highlighted, features) in enumerate(plans):
            plan = PricingPlan.objects.create(
                order=order, name=name, price=price, unit=unit,
                description=description, highlighted=highlighted, cta_text='Замовити',
            )
            for feature_order, text in enumerate(features):
                PricingFeature.objects.create(plan=plan, order=feature_order, text=text)

        faqs = [
            ('Скільки часу займає прибирання квартири?', 'У середньому прибирання однокімнатної квартири займає 2–3 години, двокімнатної — 3–4 години. Точний час залежить від площі, ступеня забруднення та обраного пакета.'),
            ('Чи потрібно бути вдома під час прибирання?', 'Ні, це не обовʼязково. Багато клієнтів передають ключі курʼєру або залишають код від домофону. Усі співробітники проходять перевірку та працюють за договором.'),
            ('Які засоби ви використовуєте?', 'Ми застосовуємо професійну сертифіковану хімію європейських брендів. За запитом можемо використати лише гіпоалергенні або дитячі засоби.'),
            ('Чи можна замовити прибирання на сьогодні?', 'Так, за наявності вільної бригади ми можемо виїхати в день звернення. Рекомендуємо бронювати заздалегідь у вихідні та святкові дні.'),
            ('Скільки коштує прибирання квартири в Дніпрі?', 'Базове прибирання — від 130 грн/м², генеральне — від 160 грн/м², після ремонту — від 200 грн/м². Хімчистка меблів — від 2200 грн. Точну суму називаємо до початку робіт, без доплат після огляду.'),
            ('Як відбувається оплата?', 'Оплата після завершення робіт готівкою, карткою або безготівково для юридичних осіб. Передоплата не потрібна для стандартних замовлень.'),
        ]
        for order, (question, answer) in enumerate(faqs):
            FAQItem.objects.create(order=order, question=question, answer=answer)

        for order, name in enumerate(['Квартира', 'Будинок', 'Офіс', 'Комерційне приміщення', 'Airbnb / оренда']):
            PropertyType.objects.create(order=order, name=name)
        for order, name in enumerate(['Підтримуюче', 'Генеральне', 'Після ремонту', 'Миття вікон', 'Хімчистка меблів']):
            CleaningType.objects.create(order=order, name=name)
        for order, label in enumerate(['08:00 – 10:00', '10:00 – 12:00', '12:00 – 14:00', '14:00 – 16:00', '16:00 – 18:00', '18:00 – 20:00']):
            TimeSlot.objects.create(order=order, label=label)

        cards = [
            ('Телефон', '', '', 'peach'),
            ('Email', '', '', 'sage'),
            ('Адреса', 'м. Дніпро та область', '', 'lavender'),
            ('Графік', 'Пн–Нд: 08:00 – 22:00', '', 'sky'),
        ]
        for order, (label, value, href, tint) in enumerate(cards):
            ContactCard.objects.create(order=order, label=label, value=value, href=href, tint=tint)

        for order, (name, url) in enumerate([
            ('Instagram', 'https://www.instagram.com/as_clean_dnipro/'),
            ('Facebook', ''),
            ('Telegram', ''),
            ('Viber', ''),
        ]):
            SocialLink.objects.create(order=order, name=name, url=url)
