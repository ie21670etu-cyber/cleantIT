from django.contrib import admin
from .models import AgenceModel, UserProfile, JournalActionModel


@admin.register(AgenceModel)
class AgenceAdmin(admin.ModelAdmin):
    list_display = ['nom', 'adresse', 'telephone', 'actif']
    list_filter = ['actif']
    search_fields = ['nom', 'adresse']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'agence']
    list_filter = ['role', 'agence']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']


@admin.register(JournalActionModel)
class JournalActionAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'action', 'module', 'reference', 'date_heure']
    list_filter = ['module', 'date_heure']
    search_fields = ['utilisateur__username', 'action', 'reference']
    readonly_fields = ['date_heure']
