import time

from django.contrib.auth.models import User
from django.test import LiveServerTestCase
from django.urls import reverse
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.browser import get_chrome_driver
from utils.for_tests.models_utils import create_company_products


class StaffTest(LiveServerTestCase):
    def setUp(self):
        self.username = 'Gabriel'
        self.password = '123'

        User.objects.create_user(
            username=self.username, password=self.password
        ).save()

        self.browser = get_chrome_driver()

    def login_user(self):
        self.browser.get(
            self.live_server_url + reverse('authors:login')
        )

        # Por algum motivo aqui ainda precisa do sleep
        time.sleep(1)
        username = WebDriverWait(self.browser, 10).until(
            EC.element_to_be_clickable(
                (By.ID, 'id_username')
            )
        )
        username.send_keys(self.username)

        password = self.browser.find_element(By.ID, 'id_password')
        password.send_keys(self.password)
        password.send_keys(Keys.ENTER)

    def test_product_session(self):
        self.login_user()

        # Gerente decide criar 2 produtos novos para sua nova cotação
        self.browser.get(self.live_server_url + reverse(
            'staff:list_all_sessions'
        ))

        WebDriverWait(self.browser, 10).until(
            EC.element_to_be_clickable(
                (By.LINK_TEXT, 'Novo produto')
            )
        ).click()

        product_1_name = 'product 1'
        product_2_name = 'product 2'

        product_name = self.browser.find_element(By.ID, 'id_product_name')
        product_name.send_keys(product_1_name)
        product_name.send_keys(Keys.ENTER)

        # Após criar o produto, ele nota a mensagem de sucesso
        success_message = self.browser.find_element(
            By.CLASS_NAME, 'success'
        ).text

        self.assertEqual(
            success_message, f'Produto "{product_1_name}" criado com sucesso!'
        )

        product_name = self.browser.find_element(By.ID, 'id_product_name')
        product_name.send_keys(product_2_name)
        product_name.send_keys(Keys.ENTER)

        # Depois disso, decide criar uma nova cotação(sessão) para os
        # vendedores usar
        WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.LINK_TEXT, 'Nova sessão')
            )
        ).click()

        # Ele coloca o nome e seleciona os 2 produtos que criou
        session_name = self.browser.find_element(By.NAME, 'session_name')
        session_name.send_keys('Session test')

        self.browser.find_element(
            By.XPATH, "//label[text()='product 1']"
        ).click()
        self.browser.find_element(
            By.XPATH, "//label[text()='product 2']"
        ).click()

        self.browser.find_element(
            By.XPATH, "//input[@value='Criar sessão']"
        ).click()

        # Nota a mensagem de sucesso e decide ver a sua sessão
        success_message = self.browser.find_element(
            By.CLASS_NAME, 'success'
        ).text

        self.assertEqual(success_message, 'Sessão criada com sucesso!')

        # Percebe que na verdade, só queria deixar 1 produto na
        # sessão, então ele a edita
        self.browser.find_element(By.LINK_TEXT, 'Sessões').click()
        self.browser.find_element(By.LINK_TEXT, 'Ver sessão').click()
        self.browser.find_element(By.LINK_TEXT, 'Alterar sessão').click()

        self.browser.find_element(
            By.XPATH, "//label[normalize-space()='product 1']"
        ).click()

        self.browser.find_element(
            By.XPATH, "//input[@value='Salvar alterações']"
        ).click()

        # Nota a mensagem de alteração da sessão
        success_message = self.browser.find_element(
            By.CLASS_NAME, 'success'
        ).text

        self.assertEqual(success_message, 'Sessão alterada com sucesso!')

        # nota o link da sessão abaixo e clica para testar se tudo
        # está funcionando
        self.browser.find_element(By.LINK_TEXT, 'Ver sessão').click()

        WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.LINK_TEXT, 'Abrir formulário de preços')
            )
        ).click()

        product_2 = WebDriverWait(self.browser, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//label[normalize-space()='product 2:']")
            )
        ).text

        self.assertEqual(f'{product_2_name}:', product_2)

    def test_purchased_products_and_dashboard(self):
        self.login_user()

        # Depois dos vendedores enviarem seus respectivos preços
        session_question = create_company_products(quantity=5)

        # ele entra na dashboard para ver os mais baratos
        self.browser.get(self.live_server_url + reverse('staff:dashboard'))

        # Ele pesquisa o nome do produto que ele quer e verifica
        # o mais barato
        search = self.browser.find_element(By.ID, 'site-search')
        search.send_keys('product 1')
        search.send_keys(Keys.ENTER)

        first_tr = self.browser.find_elements(By.TAG_NAME, 'tr')[0]

        first_product_price = first_tr.find_element(
            By.XPATH, '//td[@data-label="Preço"]'
        ).text

        self.assertEqual(
            first_product_price, '1.99'
        )

        # Decide comprar o mais barato, então ele vai na opção de
        # todos os produtos
        self.browser.get(
            self.live_server_url + reverse(
                'staff:purchased_products', kwargs={'id': session_question.id}
            )
        )

        # Orderna por ordem de produtos
        select = Select(self.browser.find_element(By.ID, 'order-by-id'))
        select.select_by_visible_text('Produto')

        # Depois de ordenar, ele adiciona aquele que quer comprar(o + barato)

        """ Ele pega o primeiro tr, que seria o produto mais barato,
        depois ele pega o 3 td '[2]', que é a parte dos preços """
        first_tr = self.browser.find_elements(By.TAG_NAME, 'tr')[0]
        first_product_price = self.browser.find_elements(
            By.TAG_NAME, 'td'
        )[2].text

        self.assertEqual(
            first_product_price, '1.99'
        )

        first_tr.find_element(
            By.XPATH, '//input[@name="selected_products"]'
        ).click()

        # E salva o produto
        first_tr.find_element(
            By.XPATH, '//input[@value="Salvar produtos comprados"]'
        ).click()

        # Após isso, ele nota a mensagem de sucesso
        success_message = self.browser.find_element(
            By.CLASS_NAME, 'success'
        ).text

        self.assertEqual(success_message, 'Salvo com sucesso!')

        # E quer ver todos os produtos que ele comprou
        self.browser.find_element(By.LINK_TEXT, 'Produtos comprados').click()

        only_tr = self.browser.find_element(By.TAG_NAME, 'tr')
        only_product_price = only_tr.find_element(
            By.XPATH, '//td[@data-label="Preço"]'
        ).text

        self.assertEqual(only_product_price, '1.99')
