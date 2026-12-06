from django.test import TestCase
from django.contrib.auth.models import User
from .models import ClickScore


class ClickerTests(TestCase):
    def test_1_home(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Кликер")

    def test_2_register(self):
        res = self.client.post("/register/", {
            "username": "user1",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        user = User.objects.get(username="user1")
        self.assertEqual(ClickScore.objects.get(user=user).score, 0)
        self.assertRedirects(res, "/clicker/")
        self.assertTrue(res.wsgi_request.user.is_authenticated)

    def test_3_login(self):
        User.objects.create_user(username="user1", password="StrongPass123!")

        # Неверный пароль -> ошибка, остаёмся на форме (код 200)
        res_bad = self.client.post("/accounts/login/", {
            "username": "user1",
            "password": "wrong_password",
        })
        self.assertEqual(res_bad.status_code, 200)
        self.assertFalse(res_bad.wsgi_request.user.is_authenticated)

        # Верный пароль -> редирект на кликер
        res_ok = self.client.post("/accounts/login/", {
            "username": "user1",
            "password": "StrongPass123!",
        })
        self.assertRedirects(res_ok, "/clicker/")

    def test_4_logout(self):
        User.objects.create_user(username="user1", password="StrongPass123!")
        self.client.login(username="user1", password="StrongPass123!")

        res = self.client.post("/accounts/logout/")
        self.assertRedirects(res, "/")
        self.assertEqual(self.client.get("/clicker/").status_code, 302)

    def test_5_clicker(self):
        # Без авторизации -> редирект на логин
        self.assertRedirects(self.client.get("/clicker/"), "/accounts/login/?next=/clicker/")

        # С авторизацией -> виден счёт 0
        user = User.objects.create_user(username="user1", password="StrongPass123!")
        ClickScore.objects.create(user=user, score=0)
        self.client.login(username="user1", password="StrongPass123!")
        self.assertContains(self.client.get("/clicker/"), "0")

        # Клик 1 -> стало 1
        self.client.post("/clicker/")
        self.assertEqual(ClickScore.objects.get(user=user).score, 1)

        # Клик 2 -> стало 2
        self.client.post("/clicker/")
        self.assertEqual(ClickScore.objects.get(user=user).score, 2)

    def test_6_isolation(self):
        u1 = User.objects.create_user(username="user1", password="StrongPass123!")
        u2 = User.objects.create_user(username="user2", password="StrongPass123!")
        ClickScore.objects.create(user=u1, score=0)
        ClickScore.objects.create(user=u2, score=0)

        self.client.login(username="user1", password="StrongPass123!")
        self.client.post("/clicker/")

        self.assertEqual(ClickScore.objects.get(user=u1).score, 1)
        self.assertEqual(ClickScore.objects.get(user=u2).score, 0)


