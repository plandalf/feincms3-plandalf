from django import template
from django.templatetags.static import static
from django.conf import settings
from django.utils.html import format_html

from ..core import settings_for

register = template.Library()


@register.simple_tag
def plandalf_sdk(*regions):
    config = getattr(settings, 'PLANDALF', {})
    try:
        host, _ = settings_for(config)
    except ValueError:
        return ''
    if config.get('everywhere') or any(' data-plandalf-' in str(html) for html in regions):
        return format_html(
            '<script defer src="{}"></script><script async src="https://{}/js/plandalf-sdk.js"></script>',
            static('feincms3_plandalf/events.js'), host,
        )
    return ''
