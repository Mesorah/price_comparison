from django.test import TestCase
from django.urls import reverse

from utils.for_tests.models_utils import create_session_question


class HomeTest(TestCase):
    def setUp(self):
        self.token, self.company = create_session_question()

    def test_uses_home_template(self):
        response = self.client.get(reverse(
            'questions:home', kwargs={'token': self.token}
        ))

        self.assertTemplateUsed(response, 'form.html')

    def test_send_form_POST_correctly(self):
        response = self.client.post(reverse(
            'questions:home', kwargs={'token': self.token}
        ), data={
            'company_name': self.company, 'product_price': ['1.99', '2.34']
        })

        self.assertRedirects(response, reverse('questions:thanks'))

    def test_send_form_POST_correctly_with_one_empty_price(self):
        response = self.client.post(reverse(
            'questions:home', kwargs={'token': self.token}
        ), data={
            'company_name': self.company, 'product_price': ['1.99', '']
        })

        self.assertRedirects(response, reverse('questions:thanks'))
        from .models import Companyproduct
        company_product = Companyproduct.objects.first()

        self.assertEqual(
            str(company_product),
            f'{company_product.company} - {company_product.product} - {company_product.company.release_date}' # noqa E501
        )

    def test_send_form_POST_correctly_with_all_empty_price(self):
        response = self.client.post(reverse(
            'questions:home', kwargs={'token': self.token}
        ), data={
            'company_name': self.company, 'product_price': ['', '']
        })

        self.assertRedirects(response, reverse(
            'questions:home', kwargs={'token': self.token})
        )

    def test_send_form_POST_invalid(self):
        response = self.client.post(reverse(
            'questions:home', kwargs={'token': self.token}
        ), data={
            # NÃO PODE USAR "," POR ISSO FICA INVÁLIDO
            'company_name': self.company, 'product_price': ['1,99', '2,34']
        })

        self.assertIn(
            'Enter a number.', response.context['form'].errors['product_price']
        )
