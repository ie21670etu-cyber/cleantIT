from django.db import models


class ObjectifModel(models.Model):
    mois = models.IntegerField()
    annee = models.IntegerField()
    objectif_auto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    objectif_domicile = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    objectif_magasin = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    class Meta:
        verbose_name = "Objectif"
        verbose_name_plural = "Objectifs"
        unique_together = ['mois', 'annee']
        ordering = ['-annee', '-mois']

    def __str__(self):
        return f"Objectifs {self.mois}/{self.annee}"

    @property
    def objectif_total(self):
        """Calcule l'objectif total"""
        return (
            self.objectif_auto +
            self.objectif_domicile +
            self.objectif_magasin
        )
