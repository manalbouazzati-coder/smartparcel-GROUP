from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import Commande, Colis, Client, Commercant, Hub, Livreur, Vehicule
from .serializers import (
    CommandeSerializer, ColisSerializer, ClientSerializer, CommercantSerializer,
    HubSerializer, LivreurSerializer, VehiculeSerializer,
)


class CommandeListAPIView(generics.ListCreateAPIView):
    queryset = Commande.objects.all()
    serializer_class = CommandeSerializer
    permission_classes = [AllowAny]


class ColisListAPIView(generics.ListCreateAPIView):
    queryset = Colis.objects.all()
    serializer_class = ColisSerializer
    permission_classes = [AllowAny]


class ClientListAPIView(generics.ListCreateAPIView):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [AllowAny]


class CommercantListAPIView(generics.ListCreateAPIView):
    queryset = Commercant.objects.all()
    serializer_class = CommercantSerializer
    permission_classes = [AllowAny]


class HubListAPIView(generics.ListCreateAPIView):
    queryset = Hub.objects.all()
    serializer_class = HubSerializer
    permission_classes = [AllowAny]


class LivreurListAPIView(generics.ListCreateAPIView):
    queryset = Livreur.objects.all()
    serializer_class = LivreurSerializer
    permission_classes = [AllowAny]


class VehiculeListAPIView(generics.ListCreateAPIView):
    queryset = Vehicule.objects.all()
    serializer_class = VehiculeSerializer
    permission_classes = [AllowAny]