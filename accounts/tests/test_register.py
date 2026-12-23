from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User

VALID_PASSWORD = "Str0ng!Passw0rd"


class RegisterViewTests(APITestCase):
    def setUp(self) -> None:
        self.url = reverse("register")
        self.payload = {
            "username": "alice",
            "email": "alice@example.com",
            "password": VALID_PASSWORD,
        }

    def test_success(self) -> None:
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["username"], "alice")
        self.assertEqual(response.data["email"], "alice@example.com")
        self.assertIn("id", response.data)
        self.assertTrue(response.data["access"])
        self.assertTrue(response.data["refresh"])
        self.assertNotIn("password", response.data)

        user = User.objects.get(username="alice")
        self.assertNotEqual(user.password, VALID_PASSWORD)
        self.assertTrue(user.check_password(VALID_PASSWORD))

    def test_email_is_normalized_to_lowercase(self) -> None:
        self.payload["email"] = "Alice@Example.COM"
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["email"], "alice@example.com")

    def test_duplicate_username(self) -> None:
        User.objects.create_user("alice", "other@example.com", VALID_PASSWORD)
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data)

    def test_duplicate_email_case_insensitive(self) -> None:
        User.objects.create_user("bob", "alice@example.com", VALID_PASSWORD)
        for email in ("alice@example.com", "ALICE@Example.com"):
            with self.subTest(email=email):
                response = self.client.post(
                    self.url, {**self.payload, "email": email}, format="json"
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("email", response.data)

    def test_weak_passwords(self) -> None:
        weak_passwords = {
            "too short": "Ab1!xyz",
            "no uppercase": "weak!passw0rd",
            "no lowercase": "WEAK!PASSW0RD",
            "no digit": "Weak!Password",
            "no special character": "WeakPassw0rd1",
            "common password": "password",
            "all numeric": "83920174659",
        }
        for name, password in weak_passwords.items():
            with self.subTest(name):
                response = self.client.post(
                    self.url, {**self.payload, "password": password}, format="json"
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("password", response.data)
        self.assertFalse(User.objects.exists())

    def test_password_similar_to_username(self) -> None:
        response = self.client.post(
            self.url, {**self.payload, "password": "Alice@example1"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_missing_fields(self) -> None:
        for field in ("username", "email", "password"):
            with self.subTest(field):
                payload = {k: v for k, v in self.payload.items() if k != field}
                response = self.client.post(self.url, payload, format="json")
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(field, response.data)
