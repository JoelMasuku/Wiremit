# Define the four transfer statuses accepted by the API.
from django.db import models


class TransferStatus(models.TextChoices):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
