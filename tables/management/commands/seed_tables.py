from django.core.management.base import BaseCommand

from tables.models import RestaurantTable


class Command(BaseCommand):
    help = "Creates RestaurantTable rows numbered 1 to 10 if they don't already exist."

    def handle(self, *args, **options):
        created_count = 0
        for number in range(1, 11):
            _, created = RestaurantTable.objects.get_or_create(table_number=number)
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Done. Created {created_count} new table(s), 10 total expected.")
        )