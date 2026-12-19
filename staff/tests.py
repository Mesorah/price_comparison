from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from questions.models import Product
from staff.models import SessionQuestion
from utils.for_tests.session_question import create_session_question


class ProductSessionTest(TestCase):
    def setUp(self):
        self.username = 'Gabriel'
        self.password = '123'

        User.objects.create_user(
            username=self.username, password=self.password
        ).save()

        self.client.login(username=self.username, password=self.password)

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

        self.assertEqual(SessionQuestion.objects.count(), 1)

    def test_uses_view_session_question_template(self):
        session = create_session_question(get_only_session=True)

        response = self.client.get(reverse(
            'staff:view_session', kwargs={'id': session.id})
        )

        self.assertTemplateUsed(response, 'view_session.html')

    def test_uses_edit_session_question_template(self):
        session = create_session_question(get_only_session=True)

        response = self.client.get(reverse(
            'staff:edit_session', kwargs={'id': session.id})
        )

        self.assertTemplateUsed(response, 'edit_session.html')

    def test_edit_session_question(self):
        session = create_session_question(get_only_session=True)

        # Como se tivesse "removido" o produto 2, deixando so o primeiro
        # produto
        response = self.client.post(
            reverse('staff:edit_session', kwargs={'id': session.id}), data={
                'selected_products': [session.products.first().id]
            }
        )

        self.assertRedirects(response, reverse('staff:list_all_sessions'))

    def test_delete_session_question(self):
        session = create_session_question(get_only_session=True)

        response = self.client.post(
            reverse('staff:delete_session', kwargs={'id': session.id})
        )

        self.assertRedirects(response, reverse('staff:list_all_sessions'))
