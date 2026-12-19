from django import forms

from questions import models


class ProductForm(forms.ModelForm):
    class Meta:
        model = models.Product
        fields = ['product_name']
        widgets = {
            'product_name': forms.TextInput(attrs={
                'placeholder': 'Adicione o nome do produto aqui...',
            }),
        }

    def clean_product_name(self):
        product_name = self.cleaned_data.get('product_name')

        if product_name is None:
            raise forms.ValidationError(
                'Não pode adicionar um produto vazio'
            )

        return product_name.strip().lower()
