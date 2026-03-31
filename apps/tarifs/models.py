from django.db import models


class PrestationAutoModel(models.Model):
    nom = models.CharField(max_length=100)
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    duree_min = models.PositiveIntegerField()
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Prestation auto"
        verbose_name_plural = "Prestations auto"
        ordering = ['prix']

    def __str__(self):
        return f"{self.nom} - {self.prix} MRU"


class TypeMeubleModel(models.Model):
    nom = models.CharField(max_length=100)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Type de meuble"
        verbose_name_plural = "Types de meubles"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class PrestationMeubleModel(models.Model):
    nom = models.CharField(max_length=100)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Prestation meublé"
        verbose_name_plural = "Prestations meublé"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class TarifMeubleModel(models.Model):
    type_meuble = models.ForeignKey(
        TypeMeubleModel,
        on_delete=models.CASCADE,
        related_name='tarifs'
    )
    prestation = models.ForeignKey(
        PrestationMeubleModel,
        on_delete=models.CASCADE,
        related_name='tarifs'
    )
    prix_m2 = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Tarif meublé"
        verbose_name_plural = "Tarifs meublé"
        unique_together = ['type_meuble', 'prestation']
        ordering = ['type_meuble', 'prestation']

    def __str__(self):
        return f"{self.type_meuble.nom} - {self.prestation.nom} - {self.prix_m2} MRU/m²"

    @classmethod
    def get_prix_m2(cls, type_meuble_id, prestation_id):
        """Récupère le prix au m² pour un type de meuble et une prestation"""
        try:
            tarif = cls.objects.get(
                type_meuble_id=type_meuble_id,
                prestation_id=prestation_id,
                actif=True
            )
            return tarif.prix_m2
        except cls.DoesNotExist:
            return 0
