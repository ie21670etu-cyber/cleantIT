from django.db import models
from apps.clients.models import ClientModel
from apps.core.models import AgenceModel


class TransactionModel(models.Model):
    TYPE_CHOICES = [
        ('complet', 'Paiement complet'),
        ('avance', 'Avance'),
        ('solde', 'Solde'),
        ('annulation', 'Annulation'),
    ]
    STATUT_CHOICES = [
        ('encaisse', 'Encaissé'),
        ('en_attente', 'En attente'),
        ('annule', 'Annulé'),
    ]
    PAIEMENT_CHOICES = [
        ('especes', 'Espèces'),
        ('bankily', 'Bankily'),
        ('masrivi', 'Masrivi'),
        ('credit', 'Crédit'),
    ]
    reference = models.CharField(max_length=20)
    type_transaction = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='complet'
    )
    client = models.ForeignKey(
        ClientModel,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    libelle_service = models.CharField(
        max_length=200,
        default='Service'
    )
    montant = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    mode_paiement = models.CharField(
        max_length=20,
        choices=PAIEMENT_CHOICES,
        default='especes'
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='en_attente'
    )
    agence = models.ForeignKey(
        AgenceModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )
    date_heure = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Transaction"
        verbose_name_plural = "Transactions"
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.reference} - {self.montant} MRU - {self.get_statut_display()}"


class ClotureCaisseModel(models.Model):
    date = models.DateField(unique=True)
    total_especes = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total_bankily = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total_masrivi = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total_credit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total_general = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    cloture_par = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Clôture de caisse"
        verbose_name_plural = "Clôtures de caisse"
        ordering = ['-date']

    def __str__(self):
        return f"Clôture du {self.date} - {self.total_general} MRU"

    def save(self, *args, **kwargs):
        """Calcule automatiquement le total général"""
        self.total_general = (
            self.total_especes +
            self.total_bankily +
            self.total_masrivi +
            self.total_credit
        )
        super().save(*args, **kwargs)
