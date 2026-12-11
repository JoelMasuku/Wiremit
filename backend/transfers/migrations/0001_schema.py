from pathlib import Path

from django.db import migrations


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    # Use the SQL schema for both the app and its test database.
    operations = [
        migrations.RunSQL(
            (Path(__file__).resolve().parents[3] / "database" / "schema.sql").read_text(encoding="utf-8"),
            reverse_sql="DROP TABLE transfers, recipients, customers;",
        )
    ]
