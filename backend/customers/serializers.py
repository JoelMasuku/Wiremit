# Validate the optional status filter on customer transfer history.
from rest_framework import serializers

from transfers.models import Transfer


class TransferFilterSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=Transfer.Status.values,
        required=False,
        error_messages={"invalid_choice": "Expected PENDING, PAID, FAILED, or CANCELLED."},
    )
