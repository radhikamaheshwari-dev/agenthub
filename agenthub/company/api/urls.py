from django.urls import path
from . import views

urlpatterns = [
    path('company/list/', views.CompanyListView.as_view(), name='company-list'),
    path('company/detail/<int:pk>/', views.CompanyDetailView.as_view(), name="company-detail"),
]