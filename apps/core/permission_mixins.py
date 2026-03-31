from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from .mixins import UserPassesTestMixin


class DashboardRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès au dashboard (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour accéder au tableau de bord.")
        return redirect('core:access_denied')


class ClientsRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès aux clients (Réceptionniste et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager', 'receptionniste']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être réceptionniste ou plus pour accéder à la gestion des clients.")
        return redirect('core:access_denied')


class LavageAutoRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès au lavage auto (Réceptionniste et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager', 'receptionniste']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être réceptionniste ou plus pour accéder au lavage auto.")
        return redirect('core:access_denied')


class LavageMeubleRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès au lavage meuble (Réceptionniste et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager', 'receptionniste']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être réceptionniste ou plus pour accéder au lavage meuble.")
        return redirect('core:access_denied')


class CaisseRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès à la caisse (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour accéder à la caisse.")
        return redirect('core:access_denied')


class RapportsRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès aux rapports (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour accéder aux rapports.")
        return redirect('core:access_denied')


class EmployesRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès aux employés (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour accéder à la gestion des employés.")
        return redirect('core:access_denied')


class TarifsRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès aux tarifs (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour accéder à la gestion des tarifs.")
        return redirect('core:access_denied')


class SettingsRequiredMixin(UserPassesTestMixin):
    """Mixin pour l'accès aux paramètres (Admin et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être administrateur pour accéder aux paramètres.")
        return redirect('core:access_denied')


# Mixins pour les actions spécifiques
class CreateCommandeRequiredMixin(UserPassesTestMixin):
    """Mixin pour la création de commandes (Réceptionniste et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager', 'receptionniste']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être réceptionniste ou plus pour créer des commandes.")
        return redirect('core:access_denied')


class ValidateCommandeRequiredMixin(UserPassesTestMixin):
    """Mixin pour la validation de commandes (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour valider des commandes.")
        return redirect('core:access_denied')


class ManageTransactionsRequiredMixin(UserPassesTestMixin):
    """Mixin pour la gestion des transactions (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour gérer les transactions.")
        return redirect('core:access_denied')


class ViewReportsRequiredMixin(UserPassesTestMixin):
    """Mixin pour la consultation des rapports (Manager et plus)"""
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        try:
            profile = self.request.user.userprofile
            return profile.role in ['super_admin', 'admin', 'manager']
        except:
            return False
    
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour consulter les rapports.")
        return redirect('core:access_denied')


# Mixin pour le flux complet
class PermissionFlowMixin:
    """Mixin pour gérer le flux complet de permissions"""
    
    def dispatch(self, request, *args, **kwargs):
        # Étape 1: Vérifier l'authentification
        if not request.user.is_authenticated:
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('core:login')
        
        # Étape 2: Vérifier si le compte est actif
        if not request.user.is_active:
            messages.error(request, "Votre compte est désactivé.")
            return redirect('core:access_denied')
        
        try:
            if not request.user.userprofile.actif:
                messages.error(request, "Votre profil est désactivé.")
                return redirect('core:access_denied')
        except:
            messages.error(request, "Profil utilisateur non trouvé.")
            return redirect('core:access_denied')
        
        # Étape 3: Vérifier les permissions spécifiques au module
        if not self.check_permissions(request):
            messages.error(request, "Permissions insuffisantes pour accéder à cette page.")
            return redirect('core:access_denied')
        
        # Étape 4: Journaliser l'accès
        from .services import JournalActionService
        JournalActionService.log_action(
            utilisateur=request.user,
            action=f"ACCÈS: {self.__class__.__name__}",
            module=self.get_module_name(),
            reference="",
            detail=f"Accès à {request.get_full_path()}"
        )
        
        return super().dispatch(request, *args, **kwargs)
    
    def check_permissions(self, request):
        """Méthode à surcharger dans les classes filles"""
        return True
    
    def get_module_name(self):
        """Retourne le nom du module"""
        return 'unknown'


# Mixins héritant de PermissionFlowMixin
class DashboardPermissionMixin(PermissionFlowMixin, DashboardRequiredMixin):
    """Mixin pour le dashboard avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'dashboard'


class ClientsPermissionMixin(PermissionFlowMixin, ClientsRequiredMixin):
    """Mixin pour les clients avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'clients'


class LavageAutoPermissionMixin(PermissionFlowMixin, LavageAutoRequiredMixin):
    """Mixin pour le lavage auto avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'lavage_auto'


class LavageMeublePermissionMixin(PermissionFlowMixin, LavageMeubleRequiredMixin):
    """Mixin pour le lavage meuble avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'lavage_meuble'


class CaissePermissionMixin(PermissionFlowMixin, CaisseRequiredMixin):
    """Mixin pour la caisse avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'caisse'


class RapportsPermissionMixin(PermissionFlowMixin, RapportsRequiredMixin):
    """Mixin pour les rapports avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'rapports'


class EmployesPermissionMixin(PermissionFlowMixin, EmployesRequiredMixin):
    """Mixin pour les employés avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'employes'


class TarifsPermissionMixin(PermissionFlowMixin, TarifsRequiredMixin):
    """Mixin pour les tarifs avec flux complet"""
    
    def check_permissions(self, request):
        return self.test_func()
    
    def get_module_name(self):
        return 'tarifs'
