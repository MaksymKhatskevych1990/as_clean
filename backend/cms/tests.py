import importlib
from datetime import datetime

from django.apps import apps
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from cms.models import ContentStamp, FAQItem, PricingPlan, Service, Statistic, Testimonial

align_public_copy = importlib.import_module('cms.migrations.0013_align_public_copy').align_public_copy


class PublicPagesTests(TestCase):
    def test_sitemap_lists_service_and_legal_pages_with_their_own_dates(self):
        ContentStamp.objects.update_or_create(pk=1)
        ContentStamp.objects.filter(pk=1).update(updated_at=timezone.make_aware(datetime(2099, 1, 1, 12, 0)))

        response = self.client.get('/sitemap.xml')
        body = response.content.decode()
        self.assertContains(response, 'https://asclean.dp.ua/khimchystka-mebliv-dnipro/')
        self.assertContains(response, 'https://asclean.dp.ua/konfidentsiinist/')
        self.assertContains(response, 'https://asclean.dp.ua/umovy/')
        self.assertIn('<loc>https://asclean.dp.ua/</loc>\n    <lastmod>2099-01-01</lastmod>', body)
        self.assertIn(
            '<loc>https://asclean.dp.ua/khimchystka-mebliv-dnipro/</loc>\n    <lastmod>2026-12-17</lastmod>',
            body,
        )

    def test_service_html_includes_heading_price_and_faq(self):
        response = self.client.get('/khimchystka-mebliv-dnipro/')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn('від 2200 грн', body)
        self.assertNotIn('від 1000', body)
        self.assertIn('<h1>Хімчистка меблів у Дніпрі</h1>', body)
        self.assertIn('Що входить', body)
        self.assertIn('Скільки коштує хімчистка меблів', body)
        self.assertIn('"price": 2200', body)
        self.assertIn('Дніпропетровська область', body)
        self.assertNotIn('images.unsplash.com', body)


class CopyAlignmentTests(TestCase):
    def test_migration_updates_chemical_price_without_touching_mattress_prices(self):
        Service.objects.create(order=0, title='Хімчистка меблів', price='від 250 грн', description='Меблі', image_url='https://images.unsplash.com/photo-1')
        FAQItem.objects.create(
            order=0,
            question='Ціни',
            answer='Хімчистка меблів — від 1000 грн. Матрац коштує від 1 000 грн.',
        )
        PricingPlan.objects.create(order=0, name='Матрац дитячий', price='від 1 000', unit='грн/сторона', description='Хімчистка дитячого матраца.')
        Testimonial.objects.create(order=0, name='Олена Коваленко', text='Вигаданий відгук', rating=5)
        Statistic.objects.create(order=0, value=12000, suffix='+', label='виконаних замовлень', decimals=0)

        align_public_copy(apps, None)

        self.assertEqual(Service.objects.get(title='Хімчистка меблів').price, 'від 2200 грн')
        self.assertEqual(Service.objects.get().image_url, '')
        answer = FAQItem.objects.get().answer
        self.assertIn('Хімчистка меблів — від 2200 грн.', answer)
        self.assertIn('від 1 000 грн', answer)
        self.assertEqual(PricingPlan.objects.get().price, 'від 1 000')
        self.assertFalse(Testimonial.objects.exists())
        self.assertFalse(Statistic.objects.filter(value=12000).exists())
        Statistic.objects.create(order=1, value=4.9, suffix='★', label='середня оцінка', decimals=1)
        align_public_copy(apps, None)
        self.assertFalse(Statistic.objects.filter(label='середня оцінка').exists())


class EmailLoginTests(TestCase):
    def test_admin_can_sign_in_with_email_when_username_differs(self):
        get_user_model().objects.create_user('manager', 'person@example.com', 'secret-pass')
        self.assertTrue(self.client.login(username='person@example.com', password='secret-pass'))
