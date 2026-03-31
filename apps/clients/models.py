from django.db import models
from django.db.models import Sum
from apps.core.models import AgenceModel


class ClientModel(models.Model):
    nom = models.CharField(max_length=100)
    telephone = models.CharField(
        max_length=20,
        unique=True
    )
    adresse = models.CharField(
        max_length=200,
        blank=True
    )
    agence = models.ForeignKey(
        AgenceModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.nom} - {self.telephone}"

    @property
    def nb_commandes(self):
        """Nombre total de commandes du client"""
        count = 0
        if hasattr(self, 'commandes_auto'):
            count += self.commandes_auto.count()
        if hasattr(self, 'commandes_dom'):
            count += self.commandes_dom.count()
        if hasattr(self, 'commandes_mag'):
            count += self.commandes_mag.count()
        return count

    @property
    def total_depense(self):
        """Total dépensé par le client"""
        total = 0
        if hasattr(self, 'commandes_auto'):
            auto_total = self.commandes_auto.aggregate(
                s=Sum('montant'))['s'] or 0
            total += auto_total
        if hasattr(self, 'commandes_dom'):
            dom_total = self.commandes_dom.aggregate(
                s=Sum('montant_total'))['s'] or 0
            total += dom_total
        if hasattr(self, 'commandes_mag'):
            mag_total = self.commandes_mag.aggregate(
                s=Sum('montant_total'))['s'] or 0
            total += mag_total
        return total

    @property
    def niveau_fidelite(self):
        """Niveau de fidélité du client"""
        nb = self.nb_commandes
        if nb >= 10:
            return 'VIP'
        if nb >= 3:
            return 'Régulier'
        return 'Nouveau'
