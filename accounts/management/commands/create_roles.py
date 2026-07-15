from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

ROLES = ["Admin", "Manager", "Staff"]


class Command(BaseCommand):
    help = "Creates the Admin, Manager, and Staff groups if they don't already exist."

    def handle(self, *args, **options):
        created_count = 0
        for role in ROLES:
            _, created = Group.objects.get_or_create(name=role)
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Done. Created {created_count} new group(s), 3 total expected.")
        )
        self.stdout.write(
            "Next: create a user in /admin/ (or via createsuperuser) and add them "
            "to one of these groups so they can log in with the matching role."
        )