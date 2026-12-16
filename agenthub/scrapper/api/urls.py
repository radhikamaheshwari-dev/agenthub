from django.urls import path
from . import views

urlpatterns = [
    path('', views.scrapper_list, name='scrapper-list'),
]