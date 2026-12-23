from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User

PASSWORD = "Str0ng!Passw0rd"


class DeleteAccountTests(APITestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password=PASSWORD
        )
        response = self.client.post(
            reverse("login"), {"username": "alice", "password": PASSWORD}
        )
        self.access = response.data["access"]
        self.refresh = response.data["refresh"]
        self.url = reverse("me")

    def _authenticate(self) -> None:
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

    def test_delete_with_correct_password(self) -> None:
        self._authenticate()
        response = self.client.delete(self.url, {"password": PASSWORD})
        self.assertEqual(response.status_code, 204)
        self.assertFalse(User.objects.filter(username="alice").exists())

    def test_delete_with_wrong_password(self) -> None:
        self._authenticate()
        response = self.client.delete(self.url, {"password": "Wrong!Passw0rd"})
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_delete_without_password(self) -> None:
        self._authenticate()
        response = self.client.delete(self.url, {})
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_delete_without_token(self) -> None:
        response = self.client.delete(self.url, {"password": PASSWORD})
        self.assertEqual(response.status_code, 401)
        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_tokens_and_login_stop_working_after_deletion(self) -> None:
        self._authenticate()
        self.client.delete(self.url, {"password": PASSWORD})

        me = self.client.get(self.url)
        self.assertEqual(me.status_code, 401)

        self.client.credentials()
        refresh = self.client.post(reverse("token-refresh"), {"refresh": self.refresh})
        self.assertEqual(refresh.status_code, 401)

        login = self.client.post(
            reverse("login"), {"username": "alice", "password": PASSWORD}
        )
        self.assertEqual(login.status_code, 401)
