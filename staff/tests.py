from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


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

    def test_invalid_POST_form(self):
        pass

    def test_uses_create_session_question_template(self):
        response = self.client.get(reverse(
            'staff:create_session_question'
        ))

        self.assertTemplateUsed(response, 'session_question.html')

    # def test_uses_edit_session_question_template(self):
    #     response = self.client.get(reverse(
    #         'staff:edit_session', id=id
    #     ))

    #     self.assertTemplateUsed(response, 'edit_session.html')
