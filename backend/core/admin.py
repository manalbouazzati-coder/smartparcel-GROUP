from django.contrib import admin
from .models import (
    Client, Commercant, Hub, RemiseCOD, Commande, Colis,
    EvenementStatut, Facture, Livreur, PassageHub,
    Reversement, PaiementCOD, Tournee,
    AffectationTournee, Vehicule
)

admin.site.register([
    Client,
    Commercant,
    Hub,
    RemiseCOD,
    Commande,
    Colis,
    EvenementStatut,
    Facture,
    Livreur,
    PassageHub,
    Reversement,
    PaiementCOD,
    Tournee,
    AffectationTournee,
    Vehicule,
])
