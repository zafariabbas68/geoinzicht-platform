from django.conf import settings

def platform_settings(request):
    """Make platform settings available in all templates"""
    return {
        'PLATFORM_NAME': 'GeoInzicht',
        'PLATFORM_VERSION': '2.0.0',
        'GOOGLE_ANALYTICS_ID': getattr(settings, 'GOOGLE_ANALYTICS_ID', ''),
        'DEBUG': settings.DEBUG,
        'PDOK_SERVICES': settings.PDOK_SERVICES,
    }
