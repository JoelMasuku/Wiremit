# Read a customer's transfers and return the newest first.
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from transfers.models import Transfer
from transfers.serializers import TransferSerializer

from .models import Customer
from .serializers import TransferFilterSerializer


@api_view(["GET"])
def customer_transfers(request, pk):
    get_object_or_404(Customer, pk=pk)
    filters = TransferFilterSerializer(data=request.query_params.dict())
    filters.is_valid(raise_exception=True)
    transfers = Transfer.objects.filter(customer_id=pk, **filters.validated_data)
    transfers = transfers.order_by("-created_at", "-id")
    return Response(TransferSerializer(transfers, many=True).data)
