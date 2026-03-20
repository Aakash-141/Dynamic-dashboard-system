from django.urls import path
from .views import dashboard_view, widget_data_api

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('api/widget/<int:widget_id>/', widget_data_api, name='widget_data_api'),
]
