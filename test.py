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
            "password": "password123",
            "password2": "password123",
        })
        user = User.objects.get(username="user1")
        self.assertEqual(ClickScore.objects.get(user=user).score, 0)
        self.assertRedirects(res, "/clicker/")
        self.assertTrue(res.wsgi_request.user.is_authenticated)

    def test_3_login(self):
        User.objects.create_user(username="user1", password="password123")

        # Неверный пароль
        res_bad = self.client.post("/login/", {"username": "user1", "password": "wrong"})
        self.assertEqual(res_bad.status_code, 200)

        # Верный пароль
        res_ok = self.client.post("/login/", {"username": "user1", "password": "password123"})
        self.assertRedirects(res_ok, "/clicker/")

    def test_4_logout(self):
        User.objects.create_user(username="user1", password="password123")
        self.client.login(username="user1", password="password123")

        res = self.client.post("/logout/")
        self.assertRedirects(res, "/")
        self.assertEqual(self.client.get("/clicker/").status_code, 302)

    def test_5_clicker(self):
        # Без логина -> редирект
        self.assertEqual(self.client.get("/clicker/").status_code, 302)

        # Создаём юзера и входим
        user = User.objects.create_user(username="user1", password="password123")
        ClickScore.objects.create(user=user, score=0)
        self.client.login(username="user1", password="password123")

        # Виден счёт 0
        self.assertContains(self.client.get("/clicker/"), "0")

        # Клик 1 -> стало 1
        self.client.post("/clicker/")
        self.assertEqual(ClickScore.objects.get(user=user).score, 1)

        # Клик 2 -> стало 2
        self.client.post("/clicker/")
        self.assertEqual(ClickScore.objects.get(user=user).score, 2)

    def test_6_isolation(self):
        u1 = User.objects.create_user(username="user1", password="password123")
        u2 = User.objects.create_user(username="user2", password="password123")
        ClickScore.objects.create(user=u1, score=0)
        ClickScore.objects.create(user=u2, score=0)

        self.client.login(username="user1", password="password123")
        self.client.post("/clicker/")

        self.assertEqual(ClickScore.objects.get(user=u1).score, 1)
        self.assertEqual(ClickScore.objects.get(user=u2).score, 0)
