# Validate transfer requests and format transfer responses.
from decimal import Decimal

from rest_framework import serializers

from customers.models import Customer
from recipients.models import Recipient

from .models import Transfer


class TransferCreateSerializer(serializers.Serializer):
    customerId = serializers.IntegerField(min_value=1, max_value=2**63 - 1)
    recipientId = serializers.IntegerField(min_value=1, max_value=2**63 - 1)
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("10.00"),
        max_value=Decimal("1000.00"),
    )

    def validate(self, data):
        customer_id = data["customerId"]
        if not Customer.objects.filter(pk=customer_id).exists():
            raise serializers.ValidationError({"customerId": "Customer does not exist."})
        if not Recipient.objects.filter(pk=data["recipientId"], customer_id=customer_id).exists():
            raise serializers.ValidationError(
                {"recipientId": "Recipient must belong to the customer."}
            )
        return data


class TransferSerializer(serializers.ModelSerializer):
    customerId = serializers.IntegerField(source="customer_id")
    recipientId = serializers.IntegerField(source="recipient_id")
    createdAt = serializers.DateTimeField(source="created_at")

    class Meta:
        model = Transfer
        fields = ("id", "customerId", "recipientId", "amount", "fee", "total", "status", "createdAt")
