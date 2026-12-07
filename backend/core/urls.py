from django.urls import path
from .views import (
    CommandeListAPIView,
    ColisListAPIView,
    ClientListAPIView,
    CommercantListAPIView,
)

urlpatterns = [
    path('commandes/', CommandeListAPIView.as_view(), name='liste-commandes'),
    path('colis/', ColisListAPIView.as_view(), name='liste-colis'),
    path('clients/', ClientListAPIView.as_view(), name='liste-clients'),
    path('commercants/', CommercantListAPIView.as_view(), name='liste-commercants'),
]