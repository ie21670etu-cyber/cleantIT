from django.contrib import admin
from .models import CommandeDomicileModel, CommandeMagasinModel, ArticleMeubleModel


@admin.register(CommandeDomicileModel)
class CommandeDomicileAdmin(admin.ModelAdmin):
    list_display = ['reference', 'client', 'adresse', 'statut', 'date_heure', 'montant_total']
    list_filter = ['statut', 'date_heure']
    search_fields = ['reference', 'client__nom', 'adresse']
    readonly_fields = ['reference', 'created_at']


@admin.register(CommandeMagasinModel)
class CommandeMagasinAdmin(admin.ModelAdmin):
    list_display = ['reference', 'client', 'date_depot', 'date_prevue', 'statut', 'montant_total']
    list_filter = ['statut', 'date_depot']
    search_fields = ['reference', 'client__nom']
    readonly_fields = ['reference', 'created_at']


@admin.register(ArticleMeubleModel)
class ArticleMeubleAdmin(admin.ModelAdmin):
    list_display = ['get_commande', 'type_meuble', 'prestation', 'longueur', 'largeur', 'sous_total']
    list_filter = ['type_meuble', 'prestation']
    search_fields = ['commande_dom__reference', 'commande_mag__reference', 'type_meuble__nom', 'prestation__nom']
    
    def get_commande(self, obj):
        if obj.commande_dom:
            return f"DOM: {obj.commande_dom.reference}"
        elif obj.commande_mag:
            return f"MAG: {obj.commande_mag.reference}"
        return "N/A"
    get_commande.short_description = "Commande"
