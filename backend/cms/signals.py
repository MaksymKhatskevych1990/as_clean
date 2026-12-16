from django.db.models.signals import post_delete, post_save

from .models import ContentStamp

_CONTENT_MODELS = (
    'SeoSettings',
    'SiteChrome',
    'SectionVisibility',
    'NavLink',
    'FooterService',
    'Hero',
    'TrustBadge',
    'ServicesSection',
    'Service',
    'WhyUsSection',
    'Advantage',
    'Statistic',
    'PortfolioSection',
    'PortfolioCategory',
    'PortfolioItem',
    'VideosSection',
    'VideoItem',
    'PricingSection',
    'PricingPlan',
    'PricingFeature',
    'TestimonialsSection',
    'Testimonial',
    'FAQSection',
    'FAQItem',
    'BookingSection',
    'PropertyType',
    'CleaningType',
    'TimeSlot',
    'ContactSection',
    'ContactCard',
    'SocialLink',
)


def _remember_content_change(sender, **kwargs):
    ContentStamp.touch()


def connect():
    from django.apps import apps

    for name in _CONTENT_MODELS:
        model = apps.get_model('cms', name)
        post_save.connect(_remember_content_change, sender=model, dispatch_uid=f'content-stamp-save-{name}')
        post_delete.connect(_remember_content_change, sender=model, dispatch_uid=f'content-stamp-delete-{name}')
