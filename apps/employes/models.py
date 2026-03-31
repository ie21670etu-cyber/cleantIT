from django.db import models
from apps.core.models import AgenceModel


class EmployeModel(models.Model):
    ROLE_CHOICES = [
        ('auto', 'Lavage auto'),
        ('meuble', 'Lavage meublé'),
        ('polyvalent', 'Polyvalent'),
    ]
    nom_complet = models.CharField(max_length=100)
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )
    telephone = models.CharField(max_length=20)
    salaire = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    date_embauche = models.DateField()
    actif = models.BooleanField(default=True)
    agence = models.ForeignKey(
        AgenceModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    class Meta:
        verbose_name = "Employé"
        verbose_name_plural = "Employés"
        ordering = ['nom_complet']

    def __str__(self):
        return f"{self.nom_complet} - {self.get_role_display()}"


class PointageModel(models.Model):
    STATUT_CHOICES = [
        ('present', 'Présent'),
        ('absent', 'Absent'),
        ('conge', 'Congé'),
    ]
    employe = models.ForeignKey(
        EmployeModel,
        on_delete=models.CASCADE,
        related_name='pointages'
    )
    date = models.DateField()
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='absent'
    )
    heure_arrivee = models.TimeField(
        null=True,
        blank=True
    )
    heure_depart = models.TimeField(
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = "Pointage"
        verbose_name_plural = "Pointages"
        unique_together = ['employe', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.employe.nom_complet} - {self.date} - {self.get_statut_display()}"

    @property
    def heures_travaillees(self):
        """Calcule le nombre d'heures travaillées"""
        if not self.heure_arrivee or not self.heure_depart:
            return 0
        from datetime import datetime
        arrivee = datetime.combine(self.date, self.heure_arrivee)
        depart = datetime.combine(self.date, self.heure_depart)
        return (depart - arrivee).seconds / 3600


class CongeModel(models.Model):
    TYPE_CHOICES = [
        ('annuel', 'Congé annuel'),
        ('maladie', 'Maladie'),
        ('sans_solde', 'Sans solde'),
    ]
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('approuve', 'Approuvé'),
        ('refuse', 'Refusé'),
    ]
    employe = models.ForeignKey(
        EmployeModel,
        on_delete=models.CASCADE,
        related_name='conges'
    )
    type_conge = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES
    )
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='en_attente'
    )
    commentaire = models.TextField(blank=True)

    class Meta:
        verbose_name = "Congé"
        verbose_name_plural = "Congés"
        ordering = ['-date_debut']

    def __str__(self):
        return f"{self.employe.nom_complet} - {self.type_conge} - {self.date_debut}"

    @property
    def nb_jours(self):
        """Nombre de jours de congé"""
        return (self.date_fin - self.date_debut).days + 1
