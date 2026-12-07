from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


# ---------------------------------------------------------------------
# A. Acteurs  (l'utilisateur et ses 6 rôles sont dans users.User)
# ---------------------------------------------------------------------
class Commercant(models.Model):
    nom = models.CharField(max_length=150)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(max_length=150, unique=True, null=True, blank=True)
    adresse = models.TextField(blank=True)

    def __str__(self):
        return self.nom


class Client(models.Model):
    nom = models.CharField(max_length=150)
    telephone = models.CharField(max_length=20)
    email = models.EmailField(max_length=150, blank=True)
    adresse = models.TextField()

    def __str__(self):
        return self.nom


class Livreur(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='livreur'
    )
    telephone = models.CharField(max_length=20)
    numero_permis = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return f"Livreur {self.utilisateur.username}"


# ---------------------------------------------------------------------
# B. Ressources de transport
# ---------------------------------------------------------------------
class Hub(models.Model):
    nom = models.CharField(max_length=100)
    adresse = models.TextField()

    def __str__(self):
        return self.nom


class Vehicule(models.Model):
    immatriculation = models.CharField(max_length=20, unique=True)
    capacite_poids = models.DecimalField(max_digits=8, decimal_places=2, help_text="kg")
    capacite_volume = models.DecimalField(max_digits=8, decimal_places=3, help_text="m3")

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(capacite_poids__gt=0), name='vehicule_poids_positif'),
            models.CheckConstraint(condition=Q(capacite_volume__gt=0), name='vehicule_volume_positif'),
        ]

    def __str__(self):
        return self.immatriculation


class Tournee(models.Model):
    class Statut(models.TextChoices):
        PLANIFIEE = 'PLANIFIEE', 'Planifiée'
        EN_COURS = 'EN_COURS', 'En cours'
        CLOTUREE = 'CLOTUREE', 'Clôturée'
        ANNULEE = 'ANNULEE', 'Annulée'

    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.PLANIFIEE)
    livreur = models.ForeignKey(Livreur, on_delete=models.PROTECT, related_name='tournees')
    vehicule = models.ForeignKey(Vehicule, on_delete=models.PROTECT, related_name='tournees')

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(date_fin__isnull=True) | Q(date_fin__gte=F('date_debut')),
                name='tournee_dates_coherentes',
            ),
        ]

    def __str__(self):
        return f"Tournée {self.pk} ({self.get_statut_display()})"


# ---------------------------------------------------------------------
# C. Commandes et colis
# ---------------------------------------------------------------------
class Commande(models.Model):
    class Statut(models.TextChoices):
        CREEE = 'CREEE', 'Créée'
        VALIDEE = 'VALIDEE', 'Validée'
        EN_COURS = 'EN_COURS', 'En cours'
        TERMINEE = 'TERMINEE', 'Terminée'
        ANNULEE = 'ANNULEE', 'Annulée'

    date_creation = models.DateTimeField(default=timezone.now)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.CREEE)
    montant_transport = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_cod = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    commercant = models.ForeignKey(Commercant, on_delete=models.PROTECT, related_name='commandes')
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='commandes')

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(montant_transport__gte=0), name='commande_transport_positif'),
            models.CheckConstraint(condition=Q(montant_cod__gte=0), name='commande_cod_positif'),
        ]

    def __str__(self):
        return f"Commande {self.pk}"


class Colis(models.Model):
    class Statut(models.TextChoices):
        CREE = 'CREE', 'Créé'
        COLLECTE = 'COLLECTE', 'Collecté'
        EN_HUB = 'EN_HUB', 'En hub'
        EN_TRANSIT = 'EN_TRANSIT', 'En transit'
        EN_LIVRAISON = 'EN_LIVRAISON', 'En livraison'
        LIVRE = 'LIVRE', 'Livré'
        ECHEC = 'ECHEC', 'Échec'
        EN_RETOUR = 'EN_RETOUR', 'En retour'
        RETOURNE = 'RETOURNE', 'Retourné'

    code_qr = models.CharField(max_length=64, unique=True)  # RG-13 : QR unique
    poids = models.DecimalField(max_digits=8, decimal_places=2)
    volume = models.DecimalField(max_digits=8, decimal_places=3)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.CREE)
    nb_tentatives = models.PositiveIntegerField(default=0)
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='colis')

    class Meta:
        verbose_name_plural = 'colis'
        constraints = [
            models.CheckConstraint(condition=Q(poids__gt=0), name='colis_poids_positif'),
            models.CheckConstraint(condition=Q(volume__gt=0), name='colis_volume_positif'),
        ]

    def __str__(self):
        return self.code_qr


class EvenementStatut(models.Model):  # RG-05 : traçabilité horodatée
    date_heure = models.DateTimeField(default=timezone.now)
    ancien_statut = models.CharField(max_length=20, blank=True)
    nouveau_statut = models.CharField(max_length=20)
    motif = models.TextField(blank=True)
    colis = models.ForeignKey(Colis, on_delete=models.CASCADE, related_name='evenements')

    class Meta:
        ordering = ['date_heure']

    def __str__(self):
        return f"{self.colis} : {self.ancien_statut} → {self.nouveau_statut}"


class PassageHub(models.Model):
    date_entree = models.DateTimeField(default=timezone.now)
    date_sortie = models.DateTimeField(null=True, blank=True)
    colis = models.ForeignKey(Colis, on_delete=models.PROTECT, related_name='passages')
    hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name='passages')

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(date_sortie__isnull=True) | Q(date_sortie__gte=F('date_entree')),
                name='passage_dates_coherentes',
            ),
        ]

    def __str__(self):
        return f"{self.colis} @ {self.hub}"


class AffectationTournee(models.Model):
    class Statut(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        LIVREE = 'LIVREE', 'Livrée'
        ECHEC = 'ECHEC', 'Échec'
        ANNULEE = 'ANNULEE', 'Annulée'

    date_affectation = models.DateTimeField(default=timezone.now)
    statut_affectation = models.CharField(max_length=20, choices=Statut.choices, default=Statut.ACTIVE)
    colis = models.ForeignKey(Colis, on_delete=models.PROTECT, related_name='affectations')
    tournee = models.ForeignKey(Tournee, on_delete=models.PROTECT, related_name='affectations')

    class Meta:
        constraints = [
            # RG-09 : un colis n'a qu'une seule affectation ACTIVE à la fois
            models.UniqueConstraint(
                fields=['colis'],
                condition=Q(statut_affectation='ACTIVE'),
                name='uq_affectation_active',
            ),
        ]

    def __str__(self):
        return f"{self.colis} → {self.tournee}"


# ---------------------------------------------------------------------
# D. Finance (COD séparé du chiffre d'affaires, RG-04)
# ---------------------------------------------------------------------
class RemiseCOD(models.Model):
    class Statut(models.TextChoices):
        A_RAPPROCHER = 'A_RAPPROCHER', 'À rapprocher'
        CONFORME = 'CONFORME', 'Conforme'
        ECART = 'ECART', 'Écart'

    date_remise = models.DateTimeField(default=timezone.now)
    montant_remis = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.A_RAPPROCHER)
    tournee = models.OneToOneField(Tournee, on_delete=models.PROTECT, related_name='remise_cod')

    class Meta:
        verbose_name = 'remise COD'
        verbose_name_plural = 'remises COD'
        constraints = [
            models.CheckConstraint(condition=Q(montant_remis__gte=0), name='remise_montant_positif'),
        ]

    def __str__(self):
        return f"Remise tournée {self.tournee_id} : {self.montant_remis}"


class Reversement(models.Model):
    class Statut(models.TextChoices):
        A_VALIDER = 'A_VALIDER', 'À valider'
        VALIDE = 'VALIDE', 'Validé'
        EFFECTUE = 'EFFECTUE', 'Effectué'

    date_reversement = models.DateTimeField(null=True, blank=True)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.A_VALIDER)
    reference_transaction = models.CharField(max_length=64, unique=True, null=True, blank=True)
    commercant = models.ForeignKey(Commercant, on_delete=models.PROTECT, related_name='reversements')

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(montant__gte=0), name='reversement_montant_positif'),
        ]

    def __str__(self):
        return f"Reversement {self.pk} : {self.montant}"


class PaiementCOD(models.Model):
    class Mode(models.TextChoices):
        ESPECES = 'ESPECES', 'Espèces'
        TERMINAL = 'TERMINAL', 'Terminal'

    class Statut(models.TextChoices):
        ENCAISSE = 'ENCAISSE', 'Encaissé'
        REMIS = 'REMIS', 'Remis'
        REVERSE = 'REVERSE', 'Reversé'

    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mode_paiement = models.CharField(max_length=20, choices=Mode.choices)
    date_paiement = models.DateTimeField(default=timezone.now)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.ENCAISSE)
    colis = models.OneToOneField(Colis, on_delete=models.PROTECT, related_name='paiement_cod')
    remise = models.ForeignKey(
        RemiseCOD, on_delete=models.PROTECT, null=True, blank=True, related_name='paiements'
    )
    reversement = models.ForeignKey(
        Reversement, on_delete=models.PROTECT, null=True, blank=True, related_name='paiements'
    )

    class Meta:
        verbose_name = 'paiement COD'
        verbose_name_plural = 'paiements COD'
        constraints = [
            models.CheckConstraint(condition=Q(montant__gt=0), name='paiement_montant_positif'),
        ]

    def __str__(self):
        return f"Paiement {self.pk} : {self.montant}"


class Facture(models.Model):
    class Statut(models.TextChoices):
        EMISE = 'EMISE', 'Émise'
        PAYEE = 'PAYEE', 'Payée'
        ANNULEE = 'ANNULEE', 'Annulée'

    date_emission = models.DateField(default=timezone.localdate)
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EMISE)
    commercant = models.ForeignKey(Commercant, on_delete=models.PROTECT, related_name='factures')

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(montant_total__gte=0), name='facture_montant_positif'),
        ]

    def __str__(self):
        return f"Facture {self.pk}"