from decimal import Decimal, ROUND_HALF_UP

from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy as _

from apps.categories.models import Category

from .validators import validate_image_size


class Brand(models.Model):
    name_fa = models.CharField(_("Name (Persian)"), max_length=100)
    name_en = models.CharField(_("Name (English)"), max_length=100)
    slug = models.SlugField(_("Slug"), max_length=120, unique=True)
    is_active = models.BooleanField(_("Active"), default=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Brand")
        verbose_name_plural = _("Brands")
        ordering = ("name_en",)

    def __str__(self):
        return self.name_en

    def get_name(self):
        if (get_language() or "fa").startswith("fa"):
            return self.name_fa
        return self.name_en


class Product(models.Model):
    name_fa = models.CharField(_("Name (Persian)"), max_length=150)
    name_en = models.CharField(_("Name (English)"), max_length=150)
    slug = models.SlugField(_("Slug"), max_length=160, unique=True)
    description_fa = models.TextField(_("Description (Persian)"))
    description_en = models.TextField(_("Description (English)"))
    brand = models.ForeignKey(
        Brand,
        verbose_name=_("Brand"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="products",
    )
    category = models.ForeignKey(
        Category,
        verbose_name=_("Category"),
        on_delete=models.CASCADE,
        related_name="products",
    )
    image = models.ImageField(
        _("Image"),
        upload_to="products/",
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=
                ["jpg", "jpeg", "png", "webp"]
                ),
            validate_image_size,
        ],
    )
    price = models.DecimalField(
        _("Price (Toman)"),
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    discount = models.PositiveSmallIntegerField(
        _("Discount (%)"),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    stock = models.PositiveIntegerField(_("Stock"), default=0, validators=[MinValueValidator(0)])
    is_active = models.BooleanField(_("Active"), default=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Product")
        verbose_name_plural = _("Products")
        ordering = ("name_en",)
        constraints = [
            models.CheckConstraint(
                condition=Q(price__gt=0),
                name="product_price_positive"),
            models.CheckConstraint(
                condition=Q(discount__gte=0) & Q(discount__lte=100),
                name="product_discount_range",
            ),
            models.CheckConstraint(condition=Q(stock__gte=0), name="product_stock_nonnegative"),
        ]

    def __str__(self):
        return self.name_en

    def get_name(self):
        if (get_language() or "fa").startswith("fa"):
            return self.name_fa
        return self.name_en

    def get_description(self):
        if (get_language() or "fa").startswith("fa"):
            return self.description_fa
        return self.description_en

    def get_absolute_url(self):
        return reverse("products:detail", args=[self.slug])

    @property
    def discounted_price(self):
        if self.discount:
            amount = self.price * (Decimal(100) - Decimal(self.discount)) / Decimal(100)
            return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return self.price

    @property
    def is_in_stock(self):
        return self.stock > 0
