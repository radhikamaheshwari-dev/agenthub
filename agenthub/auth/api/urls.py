from django.urls import path
from  . import api_views

urlpatterns = [
    path('login/', api_views.LoginView.as_view(), name="login"),
    path('refresh/', api_views.RefreshView.as_view(), name="refresh"),
    path('logout/', api_views.LogoutView.as_view(), name="logout"),
    path('me/', api_views.MeView.as_view(), name="me"),
    path("switch-company/", api_views.SwitchCompanyView.as_view(), name="switch-company"),
]