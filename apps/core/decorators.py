from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from django.http import JsonResponse
from .services import PermissionService


def permission_required(permission):
    """
    Décorateur pour vérifier si l'utilisateur a une permission spécifique
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            if not PermissionService.has_permission(request.user, permission):
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
                messages.error(request, f"Vous n'avez pas la permission '{permission}' pour accéder à cette page.")
                return redirect('/dashboard/')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def role_required(*roles):
    """
    Décorateur pour vérifier si l'utilisateur a l'un des rôles requis
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            if not PermissionService.check_role(request.user, roles):
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
                messages.error(request, "Vous n'avez pas les permissions nécessaires pour accéder à cette page.")
                return redirect('/dashboard/')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def module_required(module):
    """
    Décorateur pour vérifier si l'utilisateur peut accéder à un module
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            if not PermissionService.can_access_module(request.user, module):
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Module non autorisé', 'status': 403})
                messages.error(request, f"Vous n'êtes pas autorisé à accéder au module {module}.")
                return redirect('/dashboard/')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_required(view_func):
    """
    Décorateur pour les pages accessibles uniquement aux administrateurs
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if not PermissionService.check_role(request.user, ['admin', 'super_admin']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Cette page est réservée aux administrateurs.")
            return redirect('/dashboard/')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def manager_required(view_func):
    """
    Décorateur pour les pages accessibles aux managers et administrateurs
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if not PermissionService.check_role(request.user, ['manager', 'admin', 'super_admin']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Cette page est réservée aux managers et administrateurs.")
            return redirect('/dashboard/')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def employee_required(view_func):
    """
    Décorateur pour les pages accessibles aux employés, managers et administrateurs
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if not PermissionService.check_role(request.user, ['employe', 'receptionniste', 'manager', 'admin', 'super_admin']):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Cette page est réservée au personnel.")
            return redirect('/dashboard/')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def ajax_permission_required(permission):
    """
    Décorateur pour vérifier les permissions dans les requêtes AJAX
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            
            if not PermissionService.has_permission(request.user, permission):
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def owner_required(object_field='created_by'):
    """
    Décorateur pour vérifier si l'utilisateur est le propriétaire de la ressource
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            # Récupérer l'objet
            obj = view_func(request, *args, **kwargs)
            
            if not obj:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Ressource non trouvée', 'status': 404})
                messages.error(request, "Ressource non trouvée.")
                return redirect('/dashboard/')
            
            # Vérifier si l'utilisateur est le propriétaire
            owner = getattr(obj, object_field, None)
            if owner != request.user and not request.user.is_superuser:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non autorisé', 'status': 403})
                messages.error(request, "Vous n'êtes pas autorisé à modifier cette ressource.")
                return redirect('/dashboard/')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def department_required(*departments):
    """
    Décorateur pour vérifier si l'utilisateur appartient au département requis
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            try:
                user_department = request.user.userprofile.department
                if user_department not in departments:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'error': 'Département non autorisé', 'status': 403})
                    messages.error(request, "Vous n'êtes pas autorisé à accéder à cette section.")
                    return redirect('/dashboard/')
            except:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Profil utilisateur non trouvé', 'status': 403})
                messages.error(request, "Profil utilisateur non trouvé.")
                return redirect('/dashboard/')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def superuser_required(view_func):
    """
    Décorateur pour les pages accessibles uniquement aux superutilisateurs
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if not request.user.is_superuser:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Permissions insuffisantes', 'status': 403})
            messages.error(request, "Cette page est réservée aux superutilisateurs.")
            return redirect('/dashboard/')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def active_user_required(view_func):
    """
    Décorateur pour vérifier si l'utilisateur est actif
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Non authentifié', 'status': 401})
            messages.error(request, "Vous devez être connecté pour accéder à cette page.")
            return redirect('login')
        
        if not request.user.is_active:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Compte désactivé', 'status': 403})
            messages.error(request, "Votre compte est désactivé. Veuillez contacter l'administrateur.")
            return redirect('/dashboard/')
        
        try:
            if not request.user.userprofile.actif:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Profil désactivé', 'status': 403})
                messages.error(request, "Votre profil est désactivé. Veuillez contacter l'administrateur.")
                return redirect('/dashboard/')
        except:
            pass
        
        return view_func(request, *args, **kwargs)
    return wrapper


def time_based_access(allowed_hours=None, allowed_days=None):
    """
    Décorateur pour limiter l'accès selon le temps
    allowed_hours: tuple (start_hour, end_hour) ex: (9, 17)
    allowed_days: tuple de jours ex: (0, 1, 2, 3, 4) pour lundi-vendredi
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'error': 'Non authentifié', 'status': 401})
                messages.error(request, "Vous devez être connecté pour accéder à cette page.")
                return redirect('login')
            
            # Les superutilisateurs ont toujours accès
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            from datetime import datetime
            
            now = datetime.now()
            
            # Vérifier les heures
            if allowed_hours:
                start_hour, end_hour = allowed_hours
                if not (start_hour <= now.hour < end_hour):
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'error': 'Accès limité en heures', 'status': 403})
                    messages.error(request, f"L'accès à cette page est limité de {start_hour}h à {end_hour}h.")
                    return redirect('/dashboard/')
            
            # Vérifier les jours
            if allowed_days:
                if now.weekday() not in allowed_days:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'error': 'Accès limité en jours', 'status': 403})
                    messages.error(request, "L'accès à cette page est limité à certains jours de la semaine.")
                    return redirect('/dashboard/')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
