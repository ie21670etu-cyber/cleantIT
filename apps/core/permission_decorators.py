from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from django.http import JsonResponse
from .services import PermissionService


def dashboard_required(view_func):
    """
    Décorateur pour l'accès au dashboard (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder au tableau de bord.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour accéder au tableau de bord.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def clients_required(view_func):
    """
    Décorateur pour l'accès aux clients (Réceptionniste et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à la gestion des clients.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager', 'receptionniste']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être réceptionniste ou plus pour accéder à la gestion des clients.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def lavage_auto_required(view_func):
    """
    Décorateur pour l'accès au lavage auto (Réceptionniste et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder au lavage auto.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager', 'receptionniste']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être réceptionniste ou plus pour accéder au lavage auto.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def lavage_meuble_required(view_func):
    """
    Décorateur pour l'accès au lavage meuble (Réceptionniste et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder au lavage meuble.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager', 'receptionniste']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être réceptionniste ou plus pour accéder au lavage meuble.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def caisse_required(view_func):
    """
    Décorateur pour l'accès à la caisse (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à la caisse.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour accéder à la caisse.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def rapports_required(view_func):
    """
    Décorateur pour l'accès aux rapports (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder aux rapports.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour accéder aux rapports.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def employes_required(view_func):
    """
    Décorateur pour l'accès aux employés (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à la gestion des employés.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour accéder à la gestion des employés.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def tarifs_required(view_func):
    """
    Décorateur pour l'accès aux tarifs (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à la gestion des tarifs.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour accéder à la gestion des tarifs.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def settings_required(view_func):
    """
    Décorateur pour l'accès aux paramètres (Admin et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder aux paramètres.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être administrateur pour accéder aux paramètres.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


# Décorateurs pour les actions spécifiques
def create_commande_required(view_func):
    """
    Décorateur pour la création de commandes (Réceptionniste et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour créer des commandes.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager', 'receptionniste']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être réceptionniste ou plus pour créer des commandes.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def validate_commande_required(view_func):
    """
    Décorateur pour la validation de commandes (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour valider des commandes.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour valider des commandes.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def manage_transactions_required(view_func):
    """
    Décorateur pour la gestion des transactions (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour gérer les transactions.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour gérer les transactions.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def view_reports_required(view_func):
    """
    Décorateur pour la consultation des rapports (Manager et plus)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour consulter les rapports.")
            return redirect('core:login')
        
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Vous devez être manager ou plus pour consulter les rapports.")
            return redirect('core:access_denied')
        
        return view_func(request, *args, **kwargs)
    return wrapper


# Décorateur pour le flux complet
def permission_flow(module_name):
    """
    Décorateur pour le flux complet de permissions
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Étape 1: Vérifier l'authentification
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('core:login')
            
            # Étape 2: Vérifier si le compte est actif
            if not request.user.is_active:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Compte désactivé', 'status': 403})
                messages.error(request, "Votre compte est désactivé.")
                return redirect('core:access_denied')
            
            try:
                if not request.user.userprofile.actif:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'error': 'Profil désactivé', 'status': 403})
                    messages.error(request, "Votre profil est désactivé.")
                    return redirect('core:access_denied')
            except:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Profil non trouvé', 'status': 403})
                messages.error(request, "Profil utilisateur non trouvé.")
                return redirect('core:access_denied')
            
            # Étape 3: Vérifier les permissions spécifiques au module
            if not PermissionService.can_access_module(request.user, module_name):
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Module non autorisé', 'status': 403})
                messages.error(request, f"Vous n'êtes pas autorisé à accéder au module {module_name}.")
                return redirect('core:access_denied')
            
            # Étape 4: Journaliser l'accès
            from .services import JournalActionService
            JournalActionService.log_action(
                utilisateur=request.user,
                action=f"ACCÈS: {view_func.__name__}",
                module=module_name,
                reference="",
                detail=f"Accès à {request.get_full_path()}"
            )
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
