# Map transfer amounts, fees, statuses, and relationships to PostgreSQL.
from django.db import models
from django.utils import timezone

from customers.models import Customer
from recipients.models import Recipient

from .status import TransferStatus


class Transfer(models.Model):
    Status = TransferStatus

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    recipient = models.ForeignKey(Recipient, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "transfers"
