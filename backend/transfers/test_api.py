# Check API success and error responses against a PostgreSQL test database.
from unittest.mock import patch

from django.db import OperationalError
from rest_framework.test import APITestCase

from customers.models import Customer
from recipients.models import Recipient

from .models import Transfer


class TransferAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = Customer.objects.create(full_name="Demo A", email="a@example.test")
        cls.recipient = Recipient.objects.create(customer=cls.customer, full_name="Recipient A")
        cls.other = Customer.objects.create(full_name="Demo B", email="b@example.test")
        cls.other_recipient = Recipient.objects.create(customer=cls.other, full_name="Recipient B")

    def create_transfer(self, **overrides):
        return self.client.post(
            "/transfers",
            {"customerId": self.customer.pk, "recipientId": self.recipient.pk,
             "amount": "100.50", **overrides},
            format="json",
        )

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_health_reports_database_failure(self):
        with patch("transfers.views.connection.cursor", side_effect=OperationalError):
            response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["status"], "error")

    def test_create_and_retrieve_transfer(self):
        response = self.create_transfer()
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["fee"], "3.02")
        self.assertEqual(data["total"], "103.52")
        self.assertEqual(data["status"], "PENDING")
        self.assertEqual(self.client.get(f"/transfers/{data['id']}").json(), data)
        self.assertEqual(self.client.get("/transfers/0").status_code, 404)

    def test_rejects_invalid_inputs_without_saving(self):
        cases = [
            {"amount": "9.99"},
            {"amount": "1000.01"},
            {"amount": "50.001"},
            {"customerId": 999999},
            {"recipientId": self.other_recipient.pk},
        ]
        for invalid in cases:
            with self.subTest(invalid=invalid):
                response = self.create_transfer(**invalid)
                self.assertEqual(response.status_code, 400)
                self.assertIn(next(iter(invalid)), response.json())
        self.assertFalse(Transfer.objects.exists())

    def test_cancel_pending_and_reject_repeat(self):
        transfer_id = self.create_transfer().json()["id"]
        url = f"/transfers/{transfer_id}/cancel"
        response = self.client.patch(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "CANCELLED")
        self.assertEqual(self.client.patch(url).status_code, 409)
        self.assertEqual(self.client.patch("/transfers/0/cancel").status_code, 404)

    def test_list_scopes_orders_and_filters_transfers(self):
        first = self.create_transfer().json()["id"]
        second = self.create_transfer().json()["id"]
        self.create_transfer(customerId=self.other.pk, recipientId=self.other_recipient.pk)
        self.client.patch(f"/transfers/{first}/cancel")
        url = f"/customers/{self.customer.pk}/transfers"
        self.assertEqual([row["id"] for row in self.client.get(url).json()], [second, first])
        self.assertEqual(
            [row["id"] for row in self.client.get(f"{url}?status=CANCELLED").json()], [first]
        )
        self.assertEqual(self.client.get(f"{url}?status=UNKNOWN").status_code, 400)
        self.assertEqual(self.client.get("/customers/0/transfers").status_code, 404)
