# Register the health check and individual transfer actions.
from django.urls import path

from . import views

urlpatterns = [
    path("health", views.health),
    path("transfers", views.create_transfer),
    path("transfers/<int:pk>", views.get_transfer),
    path("transfers/<int:pk>/cancel", views.cancel_transfer),
]
