# List saved recipients for the selected customer.
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from customers.models import Customer

from .models import Recipient
from .serializers import RecipientSerializer


@api_view(["GET"])
def customer_recipients(request, pk):
    get_object_or_404(Customer, pk=pk)
    recipients = Recipient.objects.filter(customer_id=pk).order_by("full_name", "id")
    return Response(RecipientSerializer(recipients, many=True).data)
