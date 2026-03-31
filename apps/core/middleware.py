from django.utils import timezone
from django.contrib import messages
from django.shortcuts import redirect
from django.conf import settings
from .services import (
    PermissionService, UserSessionService, SecurityService,
    JournalActionService, UserProfileService
)


class PermissionMiddleware:
    """Middleware pour gérer les permissions et la sécurité"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Vérifier si l'utilisateur est authentifié
        if request.user.is_authenticated:
            # Mettre à jour la dernière connexion
            UserProfileService.update_last_login(request.user)
            
            # Créer/mettre à jour la session utilisateur
            self._track_user_session(request)
            
            # Détecter les activités suspectes
            self._check_suspicious_activity(request)
            
            # Ajouter les permissions au contexte
            self._add_permissions_to_request(request)
        
        response = self.get_response(request)
        
        # Journaliser l'action après traitement
        if request.user.is_authenticated:
            self._log_request_action(request, response)
        
        return response
    
    def _track_user_session(self, request):
        """Suit la session utilisateur"""
        try:
            session_key = request.session.session_key
            client_ip = self._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            
            # Créer ou mettre à jour la session
            UserSessionService.create_session(
                user=request.user,
                session_key=session_key,
                adresse_ip=client_ip,
                user_agent=user_agent
            )
        except Exception as e:
            # Ignorer les erreurs de suivi de session
            pass
    
    def _check_suspicious_activity(self, request):
        """Vérifie les activités suspectes"""
        try:
            suspicious, reasons = SecurityService.detect_suspicious_activity(request.user)
            
            if suspicious:
                client_ip = self._get_client_ip(request)
                SecurityService.log_security_event(
                    user=request.user,
                    event_type="Activité suspecte détectée",
                    details=f"Raisons: {', '.join(reasons)}",
                    adresse_ip=client_ip
                )
                
                # Envoyer une alerte
                messages.warning(
                    request,
                    "Une activité suspecte a été détectée. Veuillez vérifier votre compte."
                )
        except Exception as e:
            # Ignorer les erreurs de détection
            pass
    
    def _add_permissions_to_request(self, request):
        """Ajoute les permissions à l'objet request"""
        try:
            # Ajouter les permissions de l'utilisateur
            request.user_permissions = PermissionService.get_user_permissions(request.user)
            request.user_modules = PermissionService.get_accessible_modules(request.user)
            request.user_role = getattr(request.user.userprofile, 'role', 'unknown')
        except Exception as e:
            request.user_permissions = []
            request.user_modules = []
            request.user_role = 'unknown'
    
    def _log_request_action(self, request, response):
        """Journalise l'action de la requête"""
        try:
            # Ne pas journaliser les requêtes statiques
            if self._is_static_request(request):
                return
            
            # Journaliser uniquement les requêtes importantes
            if self._should_log_request(request, response):
                action = f"ACCÈS: {request.method} {request.path}"
                module = self._get_module_from_path(request.path)
                client_ip = self._get_client_ip(request)
                user_agent = request.META.get('HTTP_USER_AGENT', '')
                
                JournalActionService.log_action(
                    utilisateur=request.user,
                    action=action,
                    module=module,
                    reference="",
                    detail=f"{request.method} {request.get_full_path()}",
                    adresse_ip=client_ip,
                    user_agent=user_agent
                )
        except Exception as e:
            # Ignorer les erreurs de journalisation
            pass
    
    def _get_client_ip(self, request):
        """Récupère l'adresse IP du client"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def _is_static_request(self, request):
        """Vérifie si c'est une requête statique"""
        static_extensions = [
            '.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.ico',
            '.svg', '.woff', '.woff2', '.ttf', '.eot'
        ]
        
        path = request.path.lower()
        return any(path.endswith(ext) for ext in static_extensions)
    
    def _should_log_request(self, request, response):
        """Détermine si la requête doit être journalisée"""
        # Journaliser uniquement les requêtes réussies (2xx, 3xx)
        if response.status_code >= 400:
            return False
        
        # Ne pas journaliser les requêtes AJAX
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return False
        
        # Journaliser uniquement les requêtes importantes
        important_paths = [
            '/dashboard/', '/lavage-auto/', '/lavage-meuble/',
            '/caisse/', '/clients/', '/employes/', '/rapports/'
        ]
        
        return any(request.path.startswith(path) for path in important_paths)
    
    def _get_module_from_path(self, path):
        """Extrait le nom du module du chemin"""
        path_mapping = {
            '/dashboard/': 'dashboard',
            '/lavage-auto/': 'lavage_auto',
            '/lavage-meuble/': 'lavage_meuble',
            '/caisse/': 'caisse',
            '/clients/': 'clients',
            '/employes/': 'employes',
            '/rapports/': 'rapports',
            '/admin/': 'admin',
        }
        
        for path_prefix, module in path_mapping.items():
            if path.startswith(path_prefix):
                return module
        
        return 'unknown'


class SecurityHeadersMiddleware:
    """Middleware pour ajouter des en-têtes de sécurité"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Ajouter des en-têtes de sécurité
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self'"
        )
        
        return response


class SessionTimeoutMiddleware:
    """Middleware pour gérer le timeout des sessions"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.user.is_authenticated:
            # Vérifier si la session a expiré
            last_activity = request.session.get('last_activity')
            
            if last_activity:
                from datetime import timedelta
                timeout = timedelta(minutes=getattr(settings, 'SESSION_TIMEOUT_MINUTES', 30))
                
                if timezone.now() - last_activity > timeout:
                    # Session expirée
                    request.session.flush()
                    messages.error(
                        request,
                        "Votre session a expiré. Veuillez vous reconnecter."
                    )
                    return redirect('login')
            
            # Mettre à jour la dernière activité
            request.session['last_activity'] = timezone.now()
        
        return self.get_response(request)


class MaintenanceMiddleware:
    """Middleware pour gérer le mode maintenance"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Vérifier si le mode maintenance est activé
        if getattr(settings, 'MAINTENANCE_MODE', False):
            # Permettre l'accès aux superutilisateurs
            if not request.user.is_superuser:
                return self._maintenance_response()
        
        return self.get_response(request)
    
    def _maintenance_response(self):
        """Retourne une réponse maintenance"""
        from django.http import HttpResponse
        from django.template import loader
        
        template = loader.get_template('core/maintenance.html')
        return HttpResponse(template.render(), status=503)
