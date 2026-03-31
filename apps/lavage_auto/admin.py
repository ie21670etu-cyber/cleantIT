from django.contrib import admin
from .models import CommandeAutoModel


@admin.register(CommandeAutoModel)
class CommandeAutoAdmin(admin.ModelAdmin):
    list_display = ['reference', 'get_client_nom', 'get_telephone', 'prestation', 'vehicule', 'plaque', 'statut', 'date_heure']
    list_filter = ['statut', 'date_heure', 'prestation']
    search_fields = ['reference', 'client__nom', 'telephone', 'vehicule', 'plaque']
    readonly_fields = ['reference', 'created_at']
    
    def get_client_nom(self, obj):
        return obj.client.nom if obj.client else "N/A"
    get_client_nom.short_description = "Client"
    
    def get_telephone(self, obj):
        return obj.client.telephone if obj.client else "N/A"
    get_telephone.short_description = "Téléphone"
