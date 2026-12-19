from django.urls import path
from scrapper.api.views import ScrapingRequestCreateView, ScrapingRequestListView, ScrapingRequestRetryView

urlpatterns = [
    path('scraping-request/create/', ScrapingRequestCreateView.as_view(), name='scrapper-request-create'),
    path('scraping-request/list/', ScrapingRequestListView.as_view(), name="scraping-request-list"),
    path("scraping-request/<int:pk>/retry/", ScrapingRequestRetryView.as_view(), name="scraping-request-retry"),
]