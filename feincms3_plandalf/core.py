"""Validation and presentation shared by the editor and public view."""
import re
from urllib.parse import urlsplit

NOTE = "For Test, add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test."
TIMER = "Deadline timers need your shop's own host. Enter letters, numbers, underscores or hyphens."
OPEN = [('modal', 'Centred box'), ('slideout', 'Panel from the side'), ('bottom', 'Sheet from the bottom'), ('fullscreen', 'Full screen')]
SHOW = [('inline', 'In the page'), ('bar', 'Floating bar'), ('banner', 'Strip at the top of the page')]
SIZE = [('standard', 'Standard'), ('compact', 'Compact'), ('wide', 'Wide'), ('fullscreen', 'Full screen')]
ALIGN = [('left', 'Left'), ('center', 'Center'), ('right', 'Right')]
MODE = [('', 'Site default'), ('live', 'Live'), ('test', 'Test')]
KINDS = [('button', 'Plandalf Buy button (open a Checkout)'), ('inline', 'Plandalf inline Checkout (pay on this page)'), ('timer', 'Plandalf Deadline timer (show time remaining)')]


def settings_for(config):
    host = config.get('host', 'admin.plandalf.dev')
    if not isinstance(host, str) or len(host) > 253 or not re.fullmatch(
        r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev', host
    ):
        raise ValueError("Invalid Plandalf host. Enter admin.plandalf.dev or your shop subdomain of plandalf.dev without a scheme or path.")
    mode = config.get('mode', 'live')
    if mode not in ('live', 'test'):
        raise ValueError("Invalid Plandalf Mode. Enter live or test.")
    if type(config.get('everywhere', False)) is not bool:
        raise ValueError("Invalid Load on every page. Enter True or False.")
    return host, mode


def slug(value, link=False):
    value = value.strip() if isinstance(value, str) else ''
    if link and value.lower().startswith(('https://', 'http://')):
        try:
            url = urlsplit(value)
            if not url.hostname or re.search(r'\s', value):
                return ''
            value = url.path.rstrip('/').split('/')[-1]
        except ValueError:
            return ''
    return value if re.fullmatch('[A-Za-z0-9_-]+', value) else ''


def errors(data):
    kind = data.kind
    if kind not in dict(KINDS):
        yield 'kind', 'Invalid Plandalf element. Select a Buy button, inline Checkout or Deadline timer.'
    if kind != 'timer' and not slug(data.link, True):
        yield 'link', 'Missing or invalid Checkout link. Enter a full Checkout URL or slug.'
    if (kind == 'timer' or (kind == 'button' and data.timer)) and not slug(data.timer):
        yield 'timer', 'Missing or invalid Timer slug. Enter letters, numbers, underscores or hyphens.'


def context(data, config):
    host, default = settings_for(config)
    if list(errors(data)):
        return {}
    result = dict(kind=data.kind, host=host)
    if data.kind != 'timer':
        result.update(link=slug(data.link, True), mode=data.mode or default)
    if data.kind != 'inline':
        result['timer'] = slug(data.timer)
    if data.kind == 'button':
        result.update(label=data.label.strip() or 'Buy now', css=data.css.strip(),
                      frame=data.frame, size=data.size, align=data.align)
    if data.kind == 'timer':
        result['layout'] = data.layout
    for key, choices in [('align', ALIGN), ('mode', MODE), ('frame', OPEN), ('size', SIZE), ('layout', SHOW)]:
        if key in result and result[key] not in dict(choices):
            return {}
    return result

