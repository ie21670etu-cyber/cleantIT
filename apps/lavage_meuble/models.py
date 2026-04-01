import uuid
from django.db import models
from apps.clients.models import ClientModel
from apps.tarifs.models import TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel
from apps.core.models import AgenceModel


def generer_reference_dom():
    """Génère une référence unique pour commande domicile"""
    return 'DOM-' + str(uuid.uuid4()).upper()[:6]


def generer_reference_mag():
    """Génère une référence unique pour commande magasin"""
    return 'MAG-' + str(uuid.uuid4()).upper()[:6]


class CommandeDomicileModel(models.Model):
    STATUT_CHOICES = [
        ('planifie', 'Planifié'),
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
        default=generer_reference_dom,
        editable=False
    )
    client = models.ForeignKey(
        ClientModel,
        on_delete=models.PROTECT,
        related_name='commandes_dom'
    )
    adresse = models.CharField(max_length=200)
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='planifie'
    )
    date_heure = models.DateTimeField()
    montant_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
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
        verbose_name = "Commande domicile"
        verbose_name_plural = "Commandes domicile"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference} - {self.client.nom} - {self.get_statut_display()}"

    @property
    def prochain_statut(self):
        """Détermine le prochain statut possible"""
        return {
            'planifie': 'en_cours',
            'en_cours': 'termine',
        }.get(self.statut)

    @property
    def label_prochain_statut(self):
        """Libellé du bouton pour le prochain statut"""
        return {
            'planifie': '▶ Démarrer',
            'en_cours': '✓ Terminer',
        }.get(self.statut, '')

    def calculer_montant_total(self):
        """Calcule le montant total à partir des articles"""
        total = sum(article.sous_total for article in self.articles.all())
        self.montant_total = total
        self.save()
        return total


class CommandeMagasinModel(models.Model):
    STATUT_CHOICES = [
        ('depose', 'Déposé'),
        ('nettoyage', 'En nettoyage'),
        ('pret', 'Prêt'),
        ('recupere', 'Récupéré'),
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
        default=generer_reference_mag,
        editable=False
    )
    client = models.ForeignKey(
        ClientModel,
        on_delete=models.PROTECT,
        related_name='commandes_mag'
    )
    date_depot = models.DateField()
    date_prevue = models.DateField()
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='depose'
    )
    montant_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    avance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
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
        verbose_name = "Commande magasin"
        verbose_name_plural = "Commandes magasin"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference} - {self.client.nom} - {self.get_statut_display()}"

    @property
    def reste_a_payer(self):
        """Calcule le reste à payer"""
        return self.montant_total - self.avance

    @property
    def prochain_statut(self):
        """Détermine le prochain statut possible"""
        return {
            'depose': 'nettoyage',
            'nettoyage': 'pret',
            'pret': 'recupere',
        }.get(self.statut)

    @property
    def label_prochain_statut(self):
        """Libellé du bouton pour le prochain statut"""
        return {
            'depose': '🧹 En nettoyage',
            'nettoyage': '✓ Prêt',
            'pret': '📦 Récupéré',
        }.get(self.statut, '')

    def calculer_montant_total(self):
        """Calcule le montant total à partir des articles"""
        total = sum(article.sous_total for article in self.articles.all())
        self.montant_total = total
        self.save()
        return total


class ArticleMeubleModel(models.Model):
    commande_dom = models.ForeignKey(
        CommandeDomicileModel,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='articles'
    )
    commande_mag = models.ForeignKey(
        CommandeMagasinModel,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='articles'
    )
    type_meuble = models.ForeignKey(
        TypeMeubleModel,
        on_delete=models.PROTECT
    )
    prestation = models.ForeignKey(
        PrestationMeubleModel,
        on_delete=models.PROTECT
    )
    longueur = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )
    largeur = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )
    prix_m2 = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    class Meta:
        verbose_name = "Article meublé"
        verbose_name_plural = "Articles meublé"
        ordering = ['type_meuble', 'prestation']

    def __str__(self):
        commande = self.commande_dom or self.commande_mag
        return f"{commande.reference} - {self.type_meuble.nom} - {self.prestation.nom}"

    @property
    def surface(self):
        """Calcule la surface de l'article"""
        return self.longueur * self.largeur

    @property
    def sous_total(self):
        """Calcule le sous-total de l'article"""
        return self.surface * self.prix_m2

    def save(self, *args, **kwargs):
        """Override pour définir automatiquement le prix_m2"""
        if not self.prix_m2:
            try:
                from apps.tarifs.services import TarifMeubleService
                self.prix_m2 = TarifMeubleService.get_prix_m2(
                    self.type_meuble_id,
                    self.prestation_id
                )
            except Exception:
                # Prix par défaut si pas de tarif trouvé
                self.prix_m2 = 500.0
        super().save(*args, **kwargs)

        # Recalculer le montant total de la commande associée
        if self.commande_dom:
            self.commande_dom.calculer_montant_total()
        elif self.commande_mag:
            self.commande_mag.calculer_montant_total()
