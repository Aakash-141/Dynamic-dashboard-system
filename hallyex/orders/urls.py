from django.urls import path
from .views import create_order, order_list, edit_order, delete_order

urlpatterns = [
    path('create/',           create_order, name='create_order'),
    path('',                  order_list,   name='order_list'),
    path('<int:order_id>/edit/',   edit_order,   name='edit_order'),
    path('<int:order_id>/delete/', delete_order, name='delete_order'),
]
