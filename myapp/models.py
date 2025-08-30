# myapp/models.py

from django.db import models
from django.contrib.auth.models import User

class Constructor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=255)

    def __str__(self):
        return self.company_name

class Supply(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name

class Selection(models.Model):
    constructor = models.ForeignKey(Constructor, on_delete=models.CASCADE)
    supply = models.ForeignKey(Supply, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.constructor} - {self.supply} ({self.quantity})"


class PooledOrderPlaceholder(models.Model):
    class Meta:
        managed = False  # No database table creation or deletion
        verbose_name = "Pooled Orders"
        verbose_name_plural = "Pooled Orders"

class PriceTier(models.Model):
    supply = models.ForeignKey(Supply, on_delete=models.CASCADE, related_name='price_tiers')
    min_quantity = models.PositiveIntegerField(help_text="Minimum quantity to get this price")
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ['min_quantity']
        verbose_name = "Price Tier"
        verbose_name_plural = "Price Tiers"

    def __str__(self):
        return f"{self.supply.name}: {self.min_quantity}+ units at ${self.price_per_unit}"
