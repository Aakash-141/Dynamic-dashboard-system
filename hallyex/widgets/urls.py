from django.urls import path
from .views import create_widget, edit_widget, delete_widget

urlpatterns = [
    path('create/',                 create_widget, name='create_widget'),
    path('<int:widget_id>/edit/',   edit_widget,   name='edit_widget'),
    path('<int:widget_id>/delete/', delete_widget, name='delete_widget'),
]
