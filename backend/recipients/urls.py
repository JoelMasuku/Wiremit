# Register the customer recipient list endpoint.
from django.urls import path

from .views import customer_recipients

urlpatterns = [
    path("customers/<int:pk>/recipients", customer_recipients),
]
