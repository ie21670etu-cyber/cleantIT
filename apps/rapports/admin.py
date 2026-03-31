from django.contrib import admin
from .models import ObjectifModel


@admin.register(ObjectifModel)
class ObjectifAdmin(admin.ModelAdmin):
    list_display = ['mois', 'annee', 'objectif_auto', 'objectif_domicile', 'objectif_magasin', 'objectif_total']
    list_filter = ['mois', 'annee']
    search_fields = ['mois', 'annee']
