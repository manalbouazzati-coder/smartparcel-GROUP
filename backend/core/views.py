from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import Commande, Colis, Client, Commercant
from .serializers import CommandeSerializer, ColisSerializer, ClientSerializer, CommercantSerializer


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