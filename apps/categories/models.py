from django.db import models
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy as _


class Category(models.Model):
    name_fa = models.CharField(_("Name (Persian)"), max_length=100)
    name_en = models.CharField(_("Name (English)"), max_length=100)
    slug = models.SlugField(_("Slug"), max_length=120, unique=True)
    description_fa = models.TextField(_("Description (Persian)"), blank=True)
    description_en = models.TextField(_("Description (English)"), blank=True)
    is_active = models.BooleanField(_("Active"), default=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")
        ordering = ("name_en",)

    def __str__(self):
        return self.name_en

    def get_absolute_url(self):
        return reverse("categories:detail", args=[self.slug])

    def get_name(self):
        if (get_language() or "fa").startswith("fa"):
            return self.name_fa
        return self.name_en

    def get_description(self):
        if (get_language() or "fa").startswith("fa"):
            return self.description_fa
        return self.description_en
