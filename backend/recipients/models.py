# Map each saved recipient to their owning customer.
from django.db import models
from django.utils import timezone

from customers.models import Customer


class Recipient(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "recipients"
