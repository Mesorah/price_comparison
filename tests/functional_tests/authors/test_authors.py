import time

from django.contrib.auth.models import User
from django.test import LiveServerTestCase
from django.urls import reverse
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from utils.browser import get_chrome_driver


class AuthenticationTest(LiveServerTestCase):
    def setUp(self):
        self.browser = get_chrome_driver()
        self.username = 'Gabriel'
        self.password = '123'

    def test_author_authentication(self):
        # João é um familiar do dono do site e precisa logar em uma conta com
        # ADMIN, Gabriel, dono do site, tinha passado o usuario e a senha para
        # ele
        User.objects.create_user(
            username=self.username, password=self.password
        ).save()

        request = self.browser.get(
            self.live_server_url + reverse('authors:login')
        )

        # No entanto, João se equivocou e colocou a senha errada e percebeu
        # mensages de erros em sua tela, frustado, João tenta novamente,
        # agora com o login correto
        username = self.browser.find_element(By.ID, 'id_username')
        username.send_keys('wrong username')

        password = self.browser.find_element(By.ID, 'id_password')
        password.send_keys('wrong password')

        form = self.browser.find_element(
            By.CLASS_NAME, 'questions-form'
        ).click()

        error_messages = self.browser.find_element(
            By.CLASS_NAME, 'error_messages'
        )
        self.assertIn('Algum campo inválido', error_messages)

        # Jõao consegue logar e é redirecionado para a pagina STAFF, após
        # isso, ele percebeu um botão de logou, e curioso resolveu apertar,
        # e então, foi redirecionado para a tela de login, desta vez, sem
        # estar logado

        username = self.browser.find_element(By.ID, 'id_username')
        username.send_keys(self.username)

        password = self.browser.find_element(By.ID, 'id_password')
        password.send_keys(self.password)

        form = self.browser.find_element(By.CLASS_NAME, 'questions-form')
        form.send_keys(Keys.ENTER)

        self.assertRedirects(
            request, self.live_server_url + reverse('staff:list_all_sessions')
        )
