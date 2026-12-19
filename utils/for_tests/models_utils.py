import uuid

from questions.models import Company, Product
from staff.models import Companyproduct, SessionQuestion


def create_products():
    product_1 = Product.objects.create(product_name='product 1')
    product_2 = Product.objects.create(product_name='product 2')

    products_ids = [product_1.id, product_2.id]

    return products_ids, product_1, product_2


def create_session():
    token = str(uuid.uuid4())
    name = 'session test'

    session = SessionQuestion.objects.create(
        token=token, name=name,
    )

    return session, token


def create_company():
    return Company.objects.create(
        company_name='company_test'
    )


# Refatorar!
def create_session_question(
        get_only_session=False, company=True, products_ids=None
):
    if products_ids is None:
        products_ids, _, _ = create_products()

    session, token = create_session()

    # Criou todos os campos, mas na sessão só falta os products
    # usando o set, adiciona/remove todos os ids do produto
    session.products.set(products_ids)

    # Se fornecer os ids, ele já retornar com tudo, para não criar itens
    # duplicados e dar conflito
    if get_only_session is True:
        if company:
            company = create_company()

        return session

    company = create_company()

    return token, company


def create_company_products(quantity=1):
    company = create_company()
    products_ids, product_1, product_2 = create_products()

    for k in range(quantity):
        Companyproduct.objects.create(
            company=company, product=product_1,
            product_price=(1.99+k)
        )

        Companyproduct.objects.create(
            company=company, product=product_2,
            product_price=(0.99+k)
        )

    session = create_session_question(
        products_ids=products_ids, company=False, get_only_session=True
    )

    return session
