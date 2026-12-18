from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthorsLoginLogoutTest(TestCase):
    def setUp(self):
        self.username = 'test_username'
        self.password = 'test_password'

        self.user = User.objects.create_user(
            username=self.username,
            password=self.password
        )

    def test_uses_login_template(self):
        response = self.client.get(reverse('authors:login'))

        self.assertTemplateUsed(response, 'login.html')

    def test_POST_login_user_authenticated(self):
        response = self.client.post(reverse('authors:login'), {
            'username': self.username,
            'password': self.password
        })

        self.assertRedirects(response, reverse('staff:list_all_sessions'))

    def test_POST_login_user_not_authenticated(self):
        response = self.client.post(reverse('authors:login'), {
            'username': 'wrong_username',
            'password': 'wrong_password'
        })

        self.assertEqual(response.status_code, 200)

    def test_logout_user(self):
        self.client.login(
            username=self.username, password=self.password
        )

        response = self.client.post(reverse('authors:logout'))

        self.assertRedirects(response, reverse('authors:login'))
