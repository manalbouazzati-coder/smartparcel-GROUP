from rest_framework import serializers
from .models import (
    Commande, Colis, Client, Commercant, Hub, Livreur, Vehicule,
    Tournee, AffectationTournee,
)


class CommandeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Commande
        fields = '__all__'


class ColisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Colis
        fields = '__all__'


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'


class CommercantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Commercant
        fields = '__all__'


class HubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hub
        fields = '__all__'


class LivreurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Livreur
        fields = '__all__'


class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicule
        fields = '__all__'


class TourneeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tournee
        fields = '__all__'


class AffectationTourneeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AffectationTournee
        fields = '__all__'