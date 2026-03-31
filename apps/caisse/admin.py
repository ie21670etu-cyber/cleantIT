from django.contrib import admin
from .models import TransactionModel, ClotureCaisseModel


@admin.register(TransactionModel)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['reference', 'type_transaction', 'montant', 'mode_paiement', 'get_client_nom', 'date_heure']
    list_filter = ['type_transaction', 'mode_paiement', 'date_heure']
    search_fields = ['reference', 'client__nom', 'libelle_service']
    readonly_fields = ['reference', 'date_heure']
    
    def get_client_nom(self, obj):
        return obj.client.nom if obj.client else "N/A"
    get_client_nom.short_description = "Client"


@admin.register(ClotureCaisseModel)
class ClotureCaisseAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_especes', 'total_bankily', 'total_masrivi', 'total_credit', 'total_general', 'cloture_par']
    list_filter = ['date', 'cloture_par']
    search_fields = ['date']
    readonly_fields = ['total_general', 'created_at']
