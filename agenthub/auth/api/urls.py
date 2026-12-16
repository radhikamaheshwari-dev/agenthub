from django.urls import path
from  . import views

urlpatterns = [
    path('', views.auth_list, name="auth_list")
]