from content_editor.admin import ContentEditorInline
from django import forms
from django.db import models


class PlandalfInline(ContentEditorInline):
    formfield_overrides = {
        models.TextField: {'widget': forms.TextInput(attrs={'class': 'vTextField'})}
    }
