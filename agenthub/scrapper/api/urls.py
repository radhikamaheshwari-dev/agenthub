from django.urls import path
from scrapper.api.views import ScrapingRequestCreateView, ScrapingRequestListView

urlpatterns = [
    path('scraping-request/create/', ScrapingRequestCreateView.as_view(), name='scrapper-request-create'),
    path('scraping-request/list/', ScrapingRequestListView.as_view(), name="scraping-request-list"),
]