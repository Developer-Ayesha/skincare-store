from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.list_products),
    path('products/create/', views.create_product),
    path('products/<str:product_id>/', views.get_product),
    path('auth/register/', views.register),
    path('auth/login/', views.login),
    path('cart/add/', views.add_to_cart),
    path('cart/', views.get_cart),
    path('orders/create/', views.create_order),
]
