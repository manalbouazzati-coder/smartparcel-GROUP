from rest_framework import serializers
from .models import Commande, Colis, Client, Commercant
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