from django.db import models


class RestaurantSettings(models.Model):
    """
    Singleton-style model — only one row should ever exist.
    Use RestaurantSettings.load() to fetch (or create) it.
    """

    restaurant_name = models.CharField(max_length=200, default="Nivedya Pure Veg Restaurant")
    logo = models.ImageField(upload_to="restaurant_logo/", null=True, blank=True)
    address = models.CharField(max_length=300, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    gst_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return self.restaurant_name