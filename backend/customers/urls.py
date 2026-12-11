# Register the customer transfer history endpoint.
from django.urls import path

from .views import customer_transfers

urlpatterns = [
    path("customers/<int:pk>/transfers", customer_transfers),
]
