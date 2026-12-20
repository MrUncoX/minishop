from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Brand, Product


class DashboardProductForm(forms.ModelForm):
    remove_image = forms.BooleanField(label=_("Remove image"), required=False)

    class Meta:
        model = Product
        fields = (
            "name_fa",
            "name_en",
            "slug",
            "description_fa",
            "description_en",
            "category",
            "brand",
            "image",
            "price",
            "discount",
            "stock",
            "is_active",
        )


class DashboardBrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ("name_fa", "name_en", "slug", "is_active")
