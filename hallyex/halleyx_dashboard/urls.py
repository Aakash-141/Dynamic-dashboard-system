from django.contrib import admin
from django.urls import path, include
from dashboard.auth_views import login_view, logout_view, register_view
from dashboard.user_views import user_list, user_create, user_edit, user_toggle_active

urlpatterns = [
    path('admin/',     admin.site.urls),
    path('orders/',    include('orders.urls')),
    path('widgets/',   include('widgets.urls')),
    path('',           include('dashboard.urls')),
    path('login/',     login_view,         name='login'),
    path('logout/',    logout_view,        name='logout'),
    path('register/',  register_view,      name='register'),
    path('users/',            user_list,          name='user_list'),
    path('users/create/',     user_create,        name='user_create'),
    path('users/<int:user_id>/edit/',   user_edit,          name='user_edit'),
    path('users/<int:user_id>/toggle/', user_toggle_active, name='user_toggle_active'),
]
