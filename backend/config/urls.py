# Combine the customer, recipient, and transfer routes.
from django.urls import include, path

urlpatterns = [
    path("", include("customers.urls")),
    path("", include("recipients.urls")),
    path("", include("transfers.urls")),
]
