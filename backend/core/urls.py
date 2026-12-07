from django.urls import path
from .views import (
    CommandeListAPIView,
    ColisListAPIView,
    ClientListAPIView,
    CommercantListAPIView,
    HubListAPIView,
    LivreurListAPIView,
    VehiculeListAPIView,
    TourneeListAPIView,
    AffectationTourneeListAPIView,
)

urlpatterns = [
    path('commandes/', CommandeListAPIView.as_view(), name='liste-commandes'),
    path('colis/', ColisListAPIView.as_view(), name='liste-colis'),
    path('clients/', ClientListAPIView.as_view(), name='liste-clients'),
    path('commercants/', CommercantListAPIView.as_view(), name='liste-commercants'),
    path('hubs/', HubListAPIView.as_view(), name='liste-hubs'),
    path('livreurs/', LivreurListAPIView.as_view(), name='liste-livreurs'),
    path('vehicules/', VehiculeListAPIView.as_view(), name='liste-vehicules'),
    path('tournees/', TourneeListAPIView.as_view(), name='liste-tournees'),
    path('affectations/', AffectationTourneeListAPIView.as_view(), name='liste-affectations'),
]