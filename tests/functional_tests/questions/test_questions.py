from django.contrib.auth.models import User
from django.test import LiveServerTestCase
from django.urls import reverse
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.browser import get_chrome_driver
from utils.for_tests.session_question import create_session_question


class QuestionsTest(LiveServerTestCase):
    def setUp(self):
        self.browser = get_chrome_driver()

        self.token, self.company = create_session_question()

        self.browser.get(self.live_server_url + reverse(
            'questions:home', kwargs={'token': self.token}
        ))

    def test_user_send_questions_form(self):
        # Vendedor recebeu o link do formularios do produtos, e verificou
        # o nome do mercado
        market_name = WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, 'site-name')
            )
        ).text

        self.assertEqual(market_name, 'SUPERMERCADO RODRIGUES')

        # Como um vendedor audácioso, tentou colocar apenas o nome da empresa,
        # deixando o resto em branco
        company_name = self.browser.find_element(By.ID, 'id_company_name')
        company_name.send_keys(self.company.company_name)

        company_name.send_keys(Keys.ENTER)

        # Mas recebeu um aviso que isso não é permitido
        error_message = WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, 'error')
            )
        ).text

        self.assertEqual(
            error_message, 'você não pode mandar a lista inteira vazia'
        )

        # Então, colocou o preços de apenas os produtos que ele tinha e foi
        # redirecionado para a página de obrigado
        company_name = self.browser.find_element(By.ID, 'id_company_name')
        company_name.send_keys(self.company.company_name)

        product_price_1 = self.browser.find_element(By.ID, 'id_price_1')
        product_price_1.send_keys(1.99)
        product_price_1.send_keys(Keys.ENTER)

        thanks_page = WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, 'thanks-text')
            )
        ).text

        self.assertEqual(thanks_page, 'Os preços foram enviados com sucesso.')
