# Map Django to the customers table created by schema.sql.
from django.db import models
from django.utils import timezone


class Customer(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(max_length=255, unique=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "customers"
