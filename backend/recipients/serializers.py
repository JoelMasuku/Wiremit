# Return the recipient ID and display name for the transfer form.
from rest_framework import serializers

from .models import Recipient


class RecipientSerializer(serializers.ModelSerializer):
    fullName = serializers.CharField(source="full_name")

    class Meta:
        model = Recipient
        fields = ("id", "fullName")
