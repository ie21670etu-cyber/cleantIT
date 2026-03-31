from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied


class RoleRequiredMixin(UserPassesTestMixin):
    """Mixin pour vérifier si l'utilisateur a le rôle requis"""
    
    required_roles = []
    redirect_url = '/dashboard/'
    
    def test_func(self):
        """Vérifie si l'utilisateur a le rôle requis"""
        if not self.request.user.is_authenticated:
            return False
        
        user_role = getattr(self.request.user, 'role', None)
        return user_role in self.required_roles
    
    def handle_no_permission(self):
        """Gère le cas où l'utilisateur n'a pas la permission"""
        if not self.request.user.is_authenticated:
            messages.error(self.request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        messages.error(self.request, f"Vous n'avez pas les permissions nécessaires pour accéder à cette page.")
        return redirect(self.redirect_url)


class AdminRequiredMixin(RoleRequiredMixin):
    """Mixin pour les pages accessibles uniquement aux administrateurs"""
    
    required_roles = ['admin']
    redirect_url = '/dashboard/'


class ManagerRequiredMixin(RoleRequiredMixin):
    """Mixin pour les pages accessibles aux managers et administrateurs"""
    
    required_roles = ['admin', 'manager']
    redirect_url = '/dashboard/'


class EmployeeRequiredMixin(RoleRequiredMixin):
    """Mixin pour les pages accessibles aux employés, managers et administrateurs"""
    
    required_roles = ['admin', 'manager', 'employee']
    redirect_url = '/dashboard/'


class OwnerRequiredMixin(UserPassesTestMixin):
    """Mixin pour vérifier si l'utilisateur est le propriétaire de la ressource"""
    
    def test_func(self):
        """Vérifie si l'utilisateur est le propriétaire"""
        if not self.request.user.is_authenticated:
            return False
        
        # Récupérer l'objet et vérifier le propriétaire
        obj = self.get_object()
        if hasattr(obj, 'created_by'):
            return obj.created_by == self.request.user
        elif hasattr(obj, 'utilisateur'):
            return obj.utilisateur == self.request.user
        elif hasattr(obj, 'user'):
            return obj.user == self.request.user
        
        return False
    
    def handle_no_permission(self):
        """Gère le cas où l'utilisateur n'est pas le propriétaire"""
        if not self.request.user.is_authenticated:
            messages.error(self.request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        messages.error(self.request, "Vous n'êtes pas autorisé à modifier cette ressource.")
        return redirect('/dashboard/')


class PermissionRequiredMixin:
    """Mixin pour vérifier les permissions spécifiques"""
    
    required_permissions = []
    
    def dispatch(self, request, *args, **kwargs):
        """Vérifie les permissions avant d'accéder à la vue"""
        if not request.user.is_authenticated:
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        # Vérifier si l'utilisateur a toutes les permissions requises
        for permission in self.required_permissions:
            if not request.user.has_perm(permission):
                messages.error(request, f"Vous n'avez pas la permission '{permission}' pour accéder à cette page.")
                return redirect('/dashboard/')
        
        return super().dispatch(request, *args, **kwargs)


class SuperUserRequiredMixin(UserPassesTestMixin):
    """Mixin pour les pages accessibles uniquement aux superutilisateurs"""
    
    def test_func(self):
        """Vérifie si l'utilisateur est un superutilisateur"""
        return self.request.user.is_authenticated and self.request.user.is_superuser
    
    def handle_no_permission(self):
        """Gère le cas où l'utilisateur n'est pas superutilisateur"""
        if not self.request.user.is_authenticated:
            messages.error(self.request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        messages.error(self.request, "Cette page est réservée aux superutilisateurs.")
        return redirect('/dashboard/')


class ActiveUserRequiredMixin(UserPassesTestMixin):
    """Mixin pour vérifier si l'utilisateur est actif"""
    
    def test_func(self):
        """Vérifie si l'utilisateur est actif"""
        return self.request.user.is_authenticated and self.request.user.is_active
    
    def handle_no_permission(self):
        """Gère le cas où l'utilisateur n'est pas actif"""
        if not self.request.user.is_authenticated:
            messages.error(self.request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        messages.error(self.request, "Votre compte est désactivé. Veuillez contacter l'administrateur.")
        return redirect('/dashboard/')


class AjaxPermissionMixin:
    """Mixin pour vérifier les permissions dans les requêtes AJAX"""
    
    required_roles = []
    
    def dispatch(self, request, *args, **kwargs):
        """Vérifie les permissions pour les requêtes AJAX"""
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            if not request.user.is_authenticated:
                return {'error': 'Non authentifié', 'status': 401}
            
            user_role = getattr(request.user, 'role', None)
            if user_role not in self.required_roles:
                return {'error': 'Permissions insuffisantes', 'status': 403}
        
        return super().dispatch(request, *args, **kwargs)


class DepartmentRequiredMixin(UserPassesTestMixin):
    """Mixin pour vérifier si l'utilisateur appartient au département requis"""
    
    required_departments = []
    
    def test_func(self):
        """Vérifie si l'utilisateur appartient au département requis"""
        if not self.request.user.is_authenticated:
            return False
        
        user_department = getattr(self.request.user, 'department', None)
        return user_department in self.required_departments
    
    def handle_no_permission(self):
        """Gère le cas où l'utilisateur n'est pas dans le bon département"""
        if not self.request.user.is_authenticated:
            messages.error(self.request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        messages.error(self.request, "Vous n'êtes pas autorisé à accéder à cette section.")
        return redirect('/dashboard/')


class TimeBasedPermissionMixin(UserPassesTestMixin):
    """Mixin pour vérifier les permissions basées sur le temps"""
    
    allowed_hours = None  # Tuple (start_hour, end_hour) ex: (9, 17)
    allowed_days = None  # Tuple de jours ex: (0, 1, 2, 3, 4) pour lundi-vendredi
    
    def test_func(self):
        """Vérifie si l'accès est autorisé selon le temps"""
        if not self.request.user.is_authenticated:
            return False
        
        from datetime import datetime
        
        now = datetime.now()
        
        # Vérifier les heures
        if self.allowed_hours:
            start_hour, end_hour = self.allowed_hours
            if not (start_hour <= now.hour < end_hour):
                return False
        
        # Vérifier les jours
        if self.allowed_days:
            if now.weekday() not in self.allowed_days:
                return False
        
        return True
    
    def handle_no_permission(self):
        """Gère le cas où l'accès n'est pas autorisé selon le temps"""
        messages.error(self.request, "L'accès à cette page est limité à certaines heures.")
        return redirect('/dashboard/')


class ConcurrentAccessMixin:
    """Mixin pour empêcher l'accès concurrent à certaines ressources"""
    
    def dispatch(self, request, *args, **kwargs):
        """Vérifie si la ressource est déjà en cours d'utilisation"""
        obj = self.get_object()
        
        # Vérifier si l'objet est verrouillé
        if hasattr(obj, 'is_locked') and obj.is_locked:
            if obj.locked_by != request.user:
                messages.error(request, f"Cette ressource est actuellement utilisée par {obj.locked_by.get_full_name()}.")
                return redirect('/dashboard/')
        
        return super().dispatch(request, *args, **kwargs)


class AuditMixin:
    """Mixin pour ajouter l'audit trail aux actions"""
    
    def form_valid(self, form):
        """Ajoute l'audit trail avant de sauvegarder"""
        response = super().form_valid(form)
        
        # Journaliser l'action
        from apps.core.services import JournalActionService
        
        action_type = "Création" if not self.object.pk else "Modification"
        model_name = self.object.__class__.__name__
        
        JournalActionService.log_action(
            utilisateur=self.request.user,
            action=f"{action_type} {model_name}",
            module=self.object.__class__._meta.app_label,
            reference=str(self.object.pk),
            detail=f"{action_type} de {model_name} #{self.object.pk}"
        )
        
        return response


class CachePermissionMixin:
    """Mixin pour gérer les permissions avec cache"""
    
    cache_timeout = 300  # 5 minutes
    
    def test_func(self):
        """Vérifie les permissions avec cache"""
        if not self.request.user.is_authenticated:
            return False
        
        from django.core.cache import cache
        
        cache_key = f"user_permissions_{self.request.user.pk}"
        cached_permissions = cache.get(cache_key)
        
        if cached_permissions is None:
            # Calculer les permissions et mettre en cache
            user_role = getattr(self.request.user, 'role', None)
            cached_permissions = {
                'role': user_role,
                'is_superuser': self.request.user.is_superuser,
                'is_staff': self.request.user.is_staff,
                'permissions': list(self.request.user.get_all_permissions())
            }
            cache.set(cache_key, cached_permissions, self.cache_timeout)
        
        # Vérifier les permissions requises
        if hasattr(self, 'required_roles'):
            return cached_permissions['role'] in self.required_roles
        
        return True
