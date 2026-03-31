from django.contrib import admin
from .models import EmployeModel, PointageModel


@admin.register(EmployeModel)
class EmployeAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'telephone', 'role', 'salaire', 'actif', 'agence']
    list_filter = ['role', 'actif', 'agence']
    search_fields = ['nom_complet', 'telephone', 'role']


@admin.register(PointageModel)
class PointageAdmin(admin.ModelAdmin):
    list_display = ['employe', 'date', 'heure_arrivee', 'heure_depart', 'statut']
    list_filter = ['statut', 'date', 'employe']
    search_fields = ['employe__nom_complet', 'date']
