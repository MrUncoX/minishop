from django import forms
from django.utils.translation import gettext_lazy as _

from .models import OrderStatus


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(label=_("Status"), choices=OrderStatus.choices)
