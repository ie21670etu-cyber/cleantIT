import uuid
from django.db import models
from apps.clients.models import ClientModel
from apps.tarifs.models import PrestationAutoModel
from apps.core.models import AgenceModel


def generer_reference_auto():
    """Génère une référence unique pour commande auto"""
    return 'AUT-' + str(uuid.uuid4()).upper()[:6]


class CommandeAutoModel(models.Model):
    STATUT_CHOICES = [
        ('attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
    ]
    PAIEMENT_CHOICES = [
        ('especes', 'Espèces'),
        ('bankily', 'Bankily'),
        ('masrivi', 'Masrivi'),
        ('credit', 'Crédit'),
    ]
    reference = models.CharField(
        max_length=20,
        unique=True,
        default=generer_reference_auto,
        editable=False
    )
    client = models.ForeignKey(
        ClientModel,
        on_delete=models.PROTECT,
        related_name='commandes_auto'
    )
    prestation = models.ForeignKey(
        PrestationAutoModel,
        on_delete=models.PROTECT
    )
    vehicule = models.CharField(max_length=100)
    plaque = models.CharField(max_length=20, blank=True)
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='attente'
    )
    date_heure = models.DateTimeField()
    montant = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    mode_paiement = models.CharField(
        max_length=20,
        choices=PAIEMENT_CHOICES,
        default='especes'
    )
    notes = models.TextField(blank=True)
    agence = models.ForeignKey(
        AgenceModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Commande auto"
        verbose_name_plural = "Commandes auto"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference} - {self.client.nom} - {self.get_statut_display()}"

    @property
    def prochain_statut(self):
        """Détermine le prochain statut possible"""
        return {
            'attente': 'en_cours',
            'en_cours': 'termine',
        }.get(self.statut)

    @property
    def label_prochain_statut(self):
        """Libellé du bouton pour le prochain statut"""
        return {
            'attente': '▶ Démarrer',
            'en_cours': '✓ Terminer',
        }.get(self.statut, '')

    def save(self, *args, **kwargs):
        """Override pour définir automatiquement le montant"""
        if not self.montant and self.prestation:
            self.montant = self.prestation.prix
        super().save(*args, **kwargs)
