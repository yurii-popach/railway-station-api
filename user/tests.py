from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase


class UserApiTests(APITestCase):
    def test_register_user(self) -> None:
        response = self.client.post(
            "/api/user/register/",
            {"email": "new@test.com", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            get_user_model().objects.filter(email="new@test.com").exists()
        )
        self.assertNotIn("password", response.data)

    def test_register_user_with_weak_password_returns_400(self) -> None:
        response = self.client.post(
            "/api/user/register/",
            {"email": "weak@test.com", "password": "12345678"},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            get_user_model().objects.filter(email="weak@test.com").exists()
        )

    def test_get_token(self) -> None:
        get_user_model().objects.create_user("a@test.com", "testpass123")
        response = self.client.post(
            "/api/user/token/",
            {"email": "a@test.com", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
