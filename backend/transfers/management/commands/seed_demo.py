from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import connection, transaction

from customers.models import Customer


class Command(BaseCommand):
    help = "Load fictional demo data into an empty Wiremit database."

    @transaction.atomic
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # Keep concurrent startups from loading duplicate demo data.
            cursor.execute("LOCK TABLE customers IN SHARE ROW EXCLUSIVE MODE")
            if Customer.objects.exists():
                self.stdout.write("Customers already exist. Skipping demo data.")
                return
            seed_file = Path(__file__).resolve().parents[4] / "database" / "sample_data.sql"
            cursor.execute(seed_file.read_text(encoding="utf-8"))
        self.stdout.write("Demo data loaded.")
