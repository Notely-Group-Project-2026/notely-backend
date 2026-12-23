from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class JWTLoginTests(APITestCase):
    username = "alice"
    email = "alice@example.com"
    password = "S3cure-pass-123"

    def setUp(self):
        self.user = User.objects.create_user(
            username=self.username, email=self.email, password=self.password
        )

    def _login(self, password=None):
        return self.client.post(
            reverse("login"),
            {"username": self.username, "password": password or self.password},
            format="json",
        )

    def test_login_returns_access_and_refresh(self):
        response = self._login()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_with_wrong_password_returns_401(self):
        response = self._login(password="wrong-password")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_returns_new_access_token(self):
        refresh = self._login().data["refresh"]
        response = self.client.post(
            reverse("token-refresh"), {"refresh": refresh}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_me_with_token_returns_user(self):
        access = self._login().data["access"]
        response = self.client.get(
            reverse("me"), HTTP_AUTHORIZATION=f"Bearer {access}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.user.id)
        self.assertEqual(response.data["username"], self.username)
        self.assertEqual(response.data["email"], self.email)

    def test_me_without_token_returns_401(self):
        response = self.client.get(reverse("me"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
