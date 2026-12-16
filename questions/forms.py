from django import forms


class QuestionsForms(forms.Form):
    company_name = forms.CharField()
    product_price = forms.DecimalField(required=False)
