import uuid

from questions.models import Company, Product
from staff.models import SessionQuestion


def create_session_question(get_only_session=False):
    token = str(uuid.uuid4())
    name = 'session test'

    product_1 = Product.objects.create(product_name='product 1')
    product_2 = Product.objects.create(product_name='product 2')

    products_ids = [product_1.id, product_2.id]

    session = SessionQuestion.objects.create(
        token=token, name=name,
    )

    # Criou todos os campos, mas na sessão só falta os products
    # usando o set, adiciona/remove todos os ids do produto
    session.products.set(products_ids)

    company = Company.objects.create(
        company_name='company_test'
    )

    if get_only_session is True:
        return session

    return token, company
