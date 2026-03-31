from django.contrib import admin
from .models import ClientModel


@admin.register(ClientModel)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'telephone', 'adresse', 'agence', 'created_at']
    list_filter = ['agence', 'created_at']
    search_fields = ['nom', 'telephone', 'adresse']
    readonly_fields = ['created_at']
