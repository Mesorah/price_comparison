from django.urls import path

from . import views

app_name = 'staff'

urlpatterns = [
    path('', views.list_all_sessions, name='list_all_sessions'),
    path(
        'create/', views.create_session_question,
        name='create_session_question'
    ),
    path('edit/<int:id>/', views.edit_session, name='edit_session'),
    path('delete/<int:id>/', views.delete_session, name='delete_session'),
    path('form/', views.create_form_product, name='create_form'),
    path('session/<int:id>/', views.view_session, name='view_session'),
    path(
        'products/<int:id>/', views.purchased_products,
        name='purchased_products'
    ),
    path(
        'products/<int:id>/save/', views.save_purchased_products,
        name='save_purchased_products'
    ),
    path(
        'products/purchased/<int:id>/', views.list_purchased_product,
        name='list_purchased_product'
    ),
    path(
        'products/purchased/order/<int:id>/', views.order_purshased_product,
        name='order_purshased_product'
    ),
    path('dashboard/', views.dashboard, name='dashboard')
]
