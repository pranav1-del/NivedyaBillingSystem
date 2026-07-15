from django.conf import settings
from django.db import models

from tables.models import RestaurantTable
from menu.models import MenuItem


class Bill(models.Model):

    PAYMENT_STATUS = (
        ("PAID", "Paid"),
        ("PENDING", "Pending"),
    )

    bill_number = models.AutoField(primary_key=True)

    table = models.ForeignKey(
        RestaurantTable,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    takeaway = models.BooleanField(default=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    gst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    cash_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    upi_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    card_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    change = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="PAID",
    )

    printed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bill {self.bill_number}"

    class Meta:
        ordering = ["-created_at"]


class BillItem(models.Model):

    bill = models.ForeignKey(
        Bill,
        on_delete=models.CASCADE,
        related_name="items",
    )

    item = models.ForeignKey(
        MenuItem,
        on_delete=models.SET_NULL,
        null=True,
    )

    quantity = models.PositiveIntegerField()

    price = models.DecimalField(max_digits=10, decimal_places=2)

    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        item_name = self.item.name if self.item else "Deleted Item"
        return f"{item_name} x {self.quantity}"


class CartItem(models.Model):

    table = models.ForeignKey(
        RestaurantTable,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField(default=1)

    def total(self):
        return self.item.price * self.quantity

    def __str__(self):
        return f"{self.item.name} ({self.quantity})"