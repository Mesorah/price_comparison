from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django_ratelimit.decorators import ratelimit

from staff.models import SessionQuestion

from . import forms, models


@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def home(request, token):
    session = get_object_or_404(SessionQuestion, token=token)
    products = session.products.all()

    if request.method == 'POST':
        form = forms.QuestionsForms(request.POST)

        if form.is_valid():
            company_name = request.POST.get('company_name')

            clean_name = company_name.strip().lower()
            cleaned_name = clean_name.title()

            product_price = request.POST.getlist('product_price')

            company, _ = models.Company.objects.get_or_create(
                company_name=cleaned_name
            )

            # verifica se a lista de preços veio vazia
            if all(item == '' for item in product_price):
                messages.error(
                    request, 'você não pode mandar a lista inteira vazia'
                )

                return redirect('questions:home', token)

            for i, product in enumerate(products):
                if product_price[i] != '':
                    models.Companyproduct.objects.create(
                        company=company, product=product,
                        product_price=product_price[i]
                    )

                # else:
                    # Adiciona a opção que não tem disponível

            return redirect('questions:thanks')

    else:
        form = forms.QuestionsForms()

    return render(
        request, 'form.html', context={
            'title': 'Forms', 'form': form,
            'products': products, 'token': token
        }
    )


def thanks(request):
    return render(request, 'thanks.html')
