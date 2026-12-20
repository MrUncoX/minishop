from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Category


class DashboardCategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = (
            "name_fa",
            "name_en",
            "slug",
            "description_fa",
            "description_en",
            "is_active",
        )
