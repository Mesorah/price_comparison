from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)

from questions.models import Companyproduct, Product

from . import forms
from .models import PurchasedProduct, SessionQuestion


@login_required(redirect_field_name="staff:login")
def create_form_product(request):
    form = forms.ProductForm()

    if request.method == 'POST':
        if request.POST.get('product_name', '') == '':
            messages.error(request, 'Não pode adicionar um produto vazio')

        else:
            form = forms.ProductForm(request.POST)

            if form.is_valid():
                product = form.save()

                messages.success(
                    request,
                    f'Produto "{product.product_name}" criado com sucesso!'
                )

                return redirect('staff:create_form')

    return render(request, 'create_form.html', context={
        'title': 'Criar formulario de produtos', 'form': form
    })


@login_required(redirect_field_name="staff:login")
def create_session_question(request):
    products = Product.objects.all()

    if request.method == 'POST':
        product_ids = request.POST.getlist('selected_products')
        session_question_name = request.POST.get('session_name')

        session_question, _ = SessionQuestion.objects.get_or_create(
            name=session_question_name
        )

        session_question.products.add(*product_ids)

        unique_url = request.build_absolute_uri(
            session_question.get_absolute_url()
        )

        messages.success(request, 'Sessão criada com sucesso!')

        return render(request, 'session_question.html', context={
            'title': 'Criar sessões de produtos', 'products': products,
            'unique_url': unique_url
        })

    return render(request, 'session_question.html', context={
        'title': 'Criar sessão de perguntas', 'products': products
    })


@login_required(redirect_field_name="staff:login")
def list_all_sessions(request):
    sessions = SessionQuestion.objects.all()

    return render(request, 'list_sessions.html', context={
        'title': 'Listar Sessões', 'sessions': sessions,
    })


@login_required(redirect_field_name="staff:login")
def view_session(request, id):
    session = get_object_or_404(SessionQuestion, id=id)
    products = session.products.all()

    model = SessionQuestion.objects.filter(id=id)
    uuid = model.first().token

    return render(request, 'view_session.html', context={
        'title': 'Ver sessão', 'session': products,
        'session_name': session, 'uuid': uuid,
        'id': id
    })


@login_required(redirect_field_name="staff:login")
def edit_session(request, id):
    session = get_object_or_404(SessionQuestion, id=id)
    session_products = session.products.all()

    products = Product.objects.all()

    if request.method == 'POST':
        selected_products_ids = request.POST.getlist('selected_products')

        session.products.set(selected_products_ids)

        messages.success(request, 'Sessão alterada com sucesso!')
        return redirect('staff:list_all_sessions')

    return render(request, 'edit_session.html', context={
        'products': products, 'id': id,
        'session_products': session_products
    })


@login_required(redirect_field_name="authors:login")
def delete_session(request, id):
    session = SessionQuestion.objects.filter(id=id)
    session.delete()

    messages.success(request, 'Sessão deletada com sucesso!')

    return redirect('staff:list_all_sessions')


@login_required(redirect_field_name="authors:login")
def dashboard(request):
    # Adiciar a pesquisa para empresa
    if request.method == 'POST':
        product_name = request.POST.get('q').strip().lower()
        get_order_by = request.POST.get('order-by')

        product = Product.objects.filter(product_name=product_name).first()

        try:
            products = Companyproduct.objects.filter(product_id=product.id)

        except AttributeError:
            messages.error(request, f'O produto "{product_name}" não existe')

            return redirect('staff:dashboard')

        if not get_order_by:
            products = products.order_by('-product_price')

        return render(request, 'dashboard.html', context={
            'products': products, 'post': True
        })

    else:
        all_products = Companyproduct.objects.all().order_by(
            '-company__release_date'
        )

        return render(request, 'dashboard.html', context={
            'products': all_products
        })




#### Refatorar essas duas funções em uma
@login_required(redirect_field_name="authors:login")
def purchased_products(request, id):
    session = get_object_or_404(SessionQuestion, id=id)
    session_products = session.products.all()

    products = Companyproduct.objects.filter(
        product__in=session_products
    )

    purchased_products = PurchasedProduct.objects.filter(
        session=session
    ).values_list('company_product_id', flat=True)

    return render(request, 'purchased_products.html', context={
        'session': session_products, 'products': products,
        'id': id, 'purchased_products': purchased_products,
        'title': 'produtos comprados'
    })


@login_required(redirect_field_name="authors:login")
def order_purshased_product(request, id):
    if request.method == 'POST':
        order_by_product = request.POST.get('order-by-products')

        session = get_object_or_404(SessionQuestion, id=id)
        session_products = session.products.all()

        products = Companyproduct.objects.filter(
            product__in=session_products
        ).order_by(f'{order_by_product}')

        purchased_products = PurchasedProduct.objects.filter(
            session=session
        ).values_list('company_product_id', flat=True)

        return render(request, 'purchased_products.html', context={
            'session': session_products, 'products': products,
            'id': id, 'purchased_products': purchased_products,
        })


@login_required(redirect_field_name="authors:login")
def save_purchased_products(request, id):
    if request.method == 'POST':
        session = get_object_or_404(SessionQuestion, id=id)
        selected_products_ids = request.POST.getlist('selected_products')

        PurchasedProduct.objects.filter(
            session=session
        ).exclude(
            company_product_id__in=selected_products_ids
        ).delete()

        for product_id in selected_products_ids:
            company_product = get_object_or_404(
                Companyproduct, id=product_id,
                product__in=session.products.all()
            )

            PurchasedProduct.objects.get_or_create(
                session=session, company_product=company_product
            )

        messages.success(request, 'Salvo com sucesso!')

        return redirect('staff:list_all_sessions')

    return redirect('staff:purchased_products', id=id)


@login_required(redirect_field_name="authors:login")
def list_purchased_product(request, id):
    purchased_products = PurchasedProduct.objects.filter(session__id=id)

    return render(request, 'list_purchased_product.html', context={
        'purchased_products': purchased_products,
        'id': id, 'title': 'Produtos Comprados'
    })
