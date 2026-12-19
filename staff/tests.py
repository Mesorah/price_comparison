from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from questions.models import Product
from staff.models import SessionQuestion
from utils.for_tests.models_utils import (
    create_company_products,
    create_session_question,
)

from .models import PurchasedProduct


def login_user(self):
    username = 'Gabriel'
    password = '123'

    User.objects.create_user(
        username=username, password=password
    ).save()

    self.client.login(username=username, password=password)

    return username, password


class ProductAndCreateSessionTest(TestCase):
    def setUp(self):
        self.username, self.password = login_user(self)

    def test_uses_list_sessions_template(self):
        response = self.client.get(reverse(
            'staff:list_all_sessions'
        ))

        self.assertTemplateUsed(response, 'list_sessions.html')

    def test_uses_create_product_form_template(self):
        response = self.client.get(reverse(
            'staff:create_form'
        ))

        self.assertTemplateUsed(response, 'create_form.html')

    def test_send_POST_valid(self):
        response = self.client.post(reverse(
            'staff:create_form'), data={
                'product_name': 'product_1'
        })

        self.assertRedirects(response, reverse('staff:create_form'))

    def test_send_empty_form(self):
        response = self.client.post(reverse(
            'staff:create_form'), data={
                'product_name': ''
        })

        self.assertEqual(response.status_code, 200)

    def test_uses_create_session_question_template(self):
        response = self.client.get(reverse(
            'staff:create_session_question'
        ))

        self.assertTemplateUsed(response, 'session_question.html')

    def test_create_session_question(self):
        product_1 = Product.objects.create(product_name='product_1')
        product_2 = Product.objects.create(product_name='product_2')

        self.client.post(reverse(
            'staff:create_session_question'
        ), data={
            'products_ids': [product_1.id, product_2.id],
            'session_name': 'Session test'
        })

        session = SessionQuestion.objects.first()

        self.assertEqual(SessionQuestion.objects.count(), 1)
        self.assertEqual(str(session), 'Session test')


class SessionTest(TestCase):
    def setUp(self):
        self.username, self.password = login_user(self)
        self.session = create_session_question(get_only_session=True)

    def test_uses_view_session_question_template(self):
        response = self.client.get(reverse(
            'staff:view_session', kwargs={'id': self.session.id})
        )

        self.assertTemplateUsed(response, 'view_session.html')

    def test_uses_edit_session_question_template(self):
        response = self.client.get(reverse(
            'staff:edit_session', kwargs={'id': self.session.id})
        )

        self.assertTemplateUsed(response, 'edit_session.html')

    def test_edit_session_question(self):
        # Como se tivesse "removido" o produto 2, deixando so o primeiro
        # produto
        response = self.client.post(
            reverse('staff:edit_session', kwargs={'id': self.session.id}),
            data={
                'selected_products': [self.session.products.first().id]
            }
        )

        self.assertRedirects(response, reverse('staff:list_all_sessions'))

    def test_delete_session_question(self):
        response = self.client.post(
            reverse('staff:delete_session', kwargs={'id': self.session.id})
        )

        self.assertRedirects(response, reverse('staff:list_all_sessions'))


class DashboardAndPurchasedProductsTest(TestCase):
    def setUp(self):
        self.username, self.password = login_user(self)
        self.session = create_company_products(quantity=5)

    def test_uses_dashboard_template(self):
        response = self.client.get(reverse(
            'staff:dashboard'
        ))

        self.assertTemplateUsed(response, 'dashboard.html')

    def test_request_POST(self):
        response = self.client.post(reverse(
            'staff:dashboard'
        ), data={'q': 'product 1'})

        self.assertTrue(response.context['post'])

    def test_request_POST_with_order_by(self):
        response = self.client.post(reverse(
            'staff:dashboard'
        ), data={'q': 'product 1', 'oder_by': True})

        self.assertTrue(response.context['post'])

    def test_request_POST_product_name_not_exist(self):
        response = self.client.post(reverse(
            'staff:dashboard'
        ), data={'q': 'wrong name'})

        self.assertRedirects(response, reverse('staff:dashboard'))

    def test_uses_purchased_products_template(self):
        response = self.client.get(reverse(
            'staff:purchased_products', kwargs={'id': self.session.id}
        ))

        self.assertTemplateUsed(response, 'purchased_products.html')

    def test_uses_order_purshased_product_template(self):
        response = self.client.post(reverse(
            'staff:order_purshased_product', kwargs={'id': self.session.id}
        ), data={'order-by-products': 'product'})

        self.assertTemplateUsed(response, 'purchased_products.html')

    def test_order_purshased_product_GET_is_redirected(self):
        response = self.client.get(reverse(
            'staff:order_purshased_product', kwargs={'id': self.session.id}
        ))

        self.assertRedirects(response, reverse(
            'staff:purchased_products', kwargs={'id': self.session.id}
        ))

    def test_save_purchased_product_GET_is_redirected(self):
        response = self.client.get(reverse(
            'staff:save_purchased_products', kwargs={'id': self.session.id}
        ))

        self.assertRedirects(response, reverse(
            'staff:purchased_products', kwargs={'id': self.session.id}
        ))

    def test_save_purchased_product_POST_is_OK(self):
        self.client.post(reverse(
            'staff:save_purchased_products', kwargs={'id': self.session.id}
        ), data={'selected_products': '1'})

        purchased_product = PurchasedProduct.objects.first()
        self.assertEqual(str(purchased_product), 'session test')
