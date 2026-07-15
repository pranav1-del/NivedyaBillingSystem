from django.db import models


class RestaurantTable(models.Model):

    table_number = models.PositiveIntegerField(unique=True)
    capacity = models.PositiveIntegerField(default=4)

    def __str__(self):
        return f"Table {self.table_number}"

    class Meta:
        ordering = ["table_number"]