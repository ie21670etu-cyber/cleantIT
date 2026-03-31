from django.contrib import admin
from .models import TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel, PrestationAutoModel


@admin.register(TypeMeubleModel)
class TypeMeubleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'actif']
    list_filter = ['actif']
    search_fields = ['nom']


@admin.register(PrestationMeubleModel)
class PrestationMeubleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'actif']
    list_filter = ['actif']
    search_fields = ['nom']


@admin.register(TarifMeubleModel)
class TarifMeubleAdmin(admin.ModelAdmin):
    list_display = ['type_meuble', 'prestation', 'prix_m2']
    list_filter = ['type_meuble', 'prestation']
    search_fields = ['type_meuble__nom', 'prestation__nom']


@admin.register(PrestationAutoModel)
class PrestationAutoAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prix', 'duree_min', 'actif']
    list_filter = ['actif']
    search_fields = ['nom']
