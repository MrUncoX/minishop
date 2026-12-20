from django import forms
from django.utils.translation import gettext_lazy as _


class CheckoutForm(forms.Form):
    first_name = forms.CharField(label=_("First name"), max_length=100)
    last_name = forms.CharField(label=_("Last name"), max_length=100)
    phone = forms.CharField(label=_("Phone"), max_length=20)
    province = forms.CharField(label=_("Province"), max_length=100)
    city = forms.CharField(label=_("City"), max_length=100)
    full_address = forms.CharField(
        label=_("Full address"),
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    postal_code = forms.CharField(label=_("Postal code"), max_length=20)
