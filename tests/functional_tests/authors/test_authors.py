from django.contrib.auth.models import User
from django.test import LiveServerTestCase
from django.urls import reverse
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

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

        self.browser.get(
            self.live_server_url + reverse('authors:login')
        )

        # No entanto, João se equivocou e colocou a senha errada e percebeu
        # mensages de erros em sua tela
        username = self.browser.find_element(By.ID, 'id_username')
        username.send_keys('wrong username')

        password = self.browser.find_element(By.ID, 'id_password')
        password.send_keys('wrong password')
        password.send_keys(Keys.ENTER)

        error_message = WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, 'error')
            )
        ).text

        self.assertIn('Nome ou Senha incorreta', error_message)

        # frustado, João tenta novamente, agora com o login correto
        username = self.browser.find_element(By.ID, 'id_username')
        username.send_keys(self.username)

        password = self.browser.find_element(By.ID, 'id_password')
        password.send_keys(self.password)
        password.send_keys(Keys.ENTER)

        self.assertEqual(
            self.browser.current_url,
            self.live_server_url + reverse('staff:list_all_sessions')
        )

        # Jõao consegue logar e é redirecionado para a pagina STAFF, após
        # isso, ele percebeu um botão de logout, e curioso resolveu apertar,
        # e então, foi redirecionado para a tela de login, desta vez, sem
        # estar logado

        WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, 'logout-btn')
            )
        ).click()

        WebDriverWait(self.browser, 10).until(
            EC.url_to_be(
                self.live_server_url + reverse('authors:login')
            )
        )

        self.assertEqual(self.browser.title, 'Login')
