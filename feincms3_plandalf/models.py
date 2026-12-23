from django.conf import settings
from django.core.checks import Error, register
from django.core.exceptions import ValidationError
from django.db import models
from django.template.loader import render_to_string

from . import core


@register()
def check_settings(**kwargs):
    try:
        core.settings_for(getattr(settings, 'PLANDALF', {}))
    except ValueError as exc:
        return [Error(str(exc), id='plandalf.E001')]
    return []


def option(name, choices, default, help_text=''):
    return models.CharField(name, max_length=16, choices=choices, default=default,
                            blank=default == '', help_text=help_text)


class Element(models.Model):
    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if problems := dict(core.errors(self)):
            raise ValidationError(problems)

    def __str__(self):
        return str(self._meta.verbose_name)


class BuyButton(Element):
    kind = 'button'
    link = models.TextField('Checkout link', help_text='Paste a Checkout URL or slug.')
    label = models.TextField('Button text', default='Buy now')
    timer = models.CharField('Timer slug', max_length=255, blank=True, help_text='Optional. ' + core.TIMER)
    frame = option('Opens as', core.OPEN, 'modal')
    size = option('Checkout size', core.SIZE, 'standard')
    align = option('Alignment', core.ALIGN, 'left')
    css = models.TextField('CSS class', default='button', blank=True)
    mode = option('Mode', core.MODE, '', core.NOTE)

    class Meta:
        abstract = True
        verbose_name = 'Plandalf Buy button (open a Checkout)'


class InlineCheckout(Element):
    kind = 'inline'
    link = models.TextField('Checkout link', help_text='Paste a Checkout URL or slug.')
    mode = option('Mode', core.MODE, '', core.NOTE)

    class Meta:
        abstract = True
        verbose_name = 'Plandalf inline Checkout (pay on this page)'


class DeadlineTimer(Element):
    kind = 'timer'
    timer = models.CharField('Timer slug', max_length=255, help_text=core.TIMER)
    layout = option('Shows as', core.SHOW, 'inline')

    class Meta:
        abstract = True
        verbose_name = 'Plandalf Deadline timer (show time remaining)'


def render(plugin, context):
    try:
        values = core.context(plugin, getattr(settings, 'PLANDALF', {}))
    except ValueError:
        return ''
    return render_to_string('feincms3_plandalf/element.html', values) if values else ''
