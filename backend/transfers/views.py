from django.db import InterfaceError, OperationalError, connection, transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .fees import calculate_fee
from .models import Transfer
from .serializers import TransferCreateSerializer, TransferSerializer


# Check PostgreSQL with a simple query.
@api_view(["GET"])
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except (OperationalError, InterfaceError):
        return Response(
            {"status": "error", "detail": "Database unavailable."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response({"status": "ok"})


# Validate the request, calculate the fee, and save a pending transfer.
@api_view(["POST"])
def create_transfer(request):
    serializer = TransferCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    amount = data["amount"]
    fee = calculate_fee(amount)
    transfer = Transfer.objects.create(
        customer_id=data["customerId"],
        recipient_id=data["recipientId"],
        amount=amount,
        fee=fee,
        total=amount + fee,
    )
    return Response(TransferSerializer(transfer).data, status=status.HTTP_201_CREATED)


# Return a transfer by ID or a 404.
@api_view(["GET"])
def get_transfer(request, pk):
    transfer = get_object_or_404(Transfer, pk=pk)
    return Response(TransferSerializer(transfer).data)


# Allow cancellation only while the transfer is pending.
@api_view(["PATCH"])
def cancel_transfer(request, pk):
    with transaction.atomic():
        # Lock the row so concurrent requests cannot both cancel it.
        transfer = get_object_or_404(Transfer.objects.select_for_update(), pk=pk)
        if transfer.status != Transfer.Status.PENDING:
            return Response(
                {"detail": "Only PENDING transfers can be cancelled."},
                status=status.HTTP_409_CONFLICT,
            )
        transfer.status = Transfer.Status.CANCELLED
        transfer.save(update_fields=["status"])
    return Response(TransferSerializer(transfer).data)
