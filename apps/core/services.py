from datetime import date
from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models import Count
from .repositories import AgenceRepository, UserProfileRepository, JournalActionRepository
from .models import UserProfile, JournalActionModel, PermissionModel, UserSessionModel


class AgenceService:
    """Service pour la gestion des agences"""
    
    @staticmethod
    def create_agence(data, utilisateur=None):
        """Crée une nouvelle agence"""
        agence = AgenceRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionRepository.create(
                utilisateur=utilisateur,
                action="Création d'agence",
                module="core",
                reference=str(agence.id),
                detail=f"Création de l'agence {agence.nom}"
            )
        
        return agence
    
    @staticmethod
    def update_agence(pk, data, utilisateur=None):
        """Met à jour une agence"""
        agence = AgenceRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and agence:
            JournalActionRepository.create(
                utilisateur=utilisateur,
                action="Modification d'agence",
                module="core",
                reference=str(agence.id),
                detail=f"Modification de l'agence {agence.nom}"
            )
        
        return agence
    
    @staticmethod
    def delete_agence(pk, utilisateur=None):
        """Supprime une agence"""
        agence = AgenceRepository.delete(pk)
        
        # Journaliser l'action
        if utilisateur and agence:
            JournalActionRepository.create(
                utilisateur=utilisateur,
                action="Suppression d'agence",
                module="core",
                reference=str(agence.id),
                detail=f"Suppression de l'agence {agence.nom}"
            )
        
        return agence


class PermissionService:
    """Service pour gérer les permissions utilisateur"""
    
    @staticmethod
    def has_permission(user, permission):
        """Vérifie si un utilisateur a une permission spécifique"""
        if not user.is_authenticated:
            return False
        
        if user.is_superuser:
            return True
        
        try:
            profile = user.userprofile
            return profile.has_permission(permission)
        except UserProfile.DoesNotExist:
            return False
    
    @staticmethod
    def can_access_module(user, module):
        """Vérifie si un utilisateur peut accéder à un module"""
        if not user.is_authenticated:
            return False
        
        if user.is_superuser:
            return True
        
        try:
            profile = user.userprofile
            return profile.can_access_module(module)
        except UserProfile.DoesNotExist:
            return False
    
    @staticmethod
    def get_user_permissions(user):
        """Retourne toutes les permissions d'un utilisateur"""
        if not user.is_authenticated:
            return []
        
        if user.is_superuser:
            return ['all']
        
        try:
            profile = user.userprofile
            return profile.get_role_permissions()
        except UserProfile.DoesNotExist:
            return []
    
    @staticmethod
    def check_role(user, required_roles):
        """Vérifie si un utilisateur a l'un des rôles requis"""
        if not user.is_authenticated:
            return False
        
        if user.is_superuser:
            return True
        
        try:
            profile = user.userprofile
            return profile.role in required_roles
        except UserProfile.DoesNotExist:
            return False
    
    @staticmethod
    def get_accessible_modules(user):
        """Retourne la liste des modules accessibles à un utilisateur"""
        if not user.is_authenticated:
            return []
        
        if user.is_superuser:
            return [
                'dashboard', 'users', 'employes', 'clients', 'lavage_auto',
                'lavage_meuble', 'caisse', 'rapports', 'settings'
            ]
        
        try:
            profile = user.userprofile
            modules = []
            
            # Vérifier chaque module
            all_modules = [
                'dashboard', 'users', 'employes', 'clients', 'lavage_auto',
                'lavage_meuble', 'caisse', 'rapports', 'settings'
            ]
            
            for module in all_modules:
                if profile.can_access_module(module):
                    modules.append(module)
            
            return modules
        except UserProfile.DoesNotExist:
            return []


class UserProfileService:
    """Service pour gérer les profils utilisateurs"""
    
    @staticmethod
    def assign_role(user, role, agence=None, utilisateur=None):
        """Assigne un rôle à un utilisateur"""
        profile = UserProfileRepository.create_or_update(user, role, agence)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionRepository.create(
                utilisateur=utilisateur,
                action="Assignation de rôle",
                module="core",
                reference=str(user.id),
                detail=f"Assignation du rôle {role} à {user.username}"
            )
        
        return profile
    
    @staticmethod
    def is_manager(user):
        """Vérifie si l'utilisateur est un manager"""
        profile = UserProfileRepository.get_by_user(user)
        return profile and profile.role in ['super_admin', 'admin', 'manager']
    
    @staticmethod
    def is_receptionniste(user):
        """Vérifie si l'utilisateur est un réceptionniste"""
        profile = UserProfileRepository.get_by_user(user)
        return profile and profile.role == 'receptionniste'
    
    @staticmethod
    def create_user_profile(user, role='receptionniste', **kwargs):
        """Crée un profil utilisateur"""
        profile_data = {
            'user': user,
            'role': role,
        }
        profile_data.update(kwargs)
        
        return UserProfile.objects.create(**profile_data)
    
    @staticmethod
    def update_user_profile(user, **kwargs):
        """Met à jour un profil utilisateur"""
        try:
            profile = user.userprofile
            for key, value in kwargs.items():
                setattr(profile, key, value)
            profile.save()
            return profile
        except UserProfile.DoesNotExist:
            return None
    
    @staticmethod
    def get_user_by_role(role):
        """Retourne les utilisateurs par rôle"""
        return User.objects.filter(
            userprofile__role=role,
            userprofile__actif=True
        ).select_related('userprofile')
    
    @staticmethod
    def get_active_users():
        """Retourne les utilisateurs actifs"""
        return User.objects.filter(
            userprofile__actif=True,
            is_active=True
        ).select_related('userprofile')
    
    @staticmethod
    def get_users_by_department(department):
        """Retourne les utilisateurs par département"""
        return User.objects.filter(
            userprofile__department=department,
            userprofile__actif=True
        ).select_related('userprofile')
    
    @staticmethod
    def update_last_login(user):
        """Met à jour la dernière connexion d'un utilisateur"""
        try:
            profile = user.userprofile
            profile.update_last_login()
        except UserProfile.DoesNotExist:
            pass
    
    @staticmethod
    def get_user_stats():
        """Retourne les statistiques des utilisateurs"""
        stats = {}
        
        # Statistiques par rôle
        role_stats = UserProfile.objects.values('role').annotate(
            count=Count('role')
        ).order_by('role')
        stats['by_role'] = {item['role']: item['count'] for item in role_stats}
        
        # Statistiques par département
        dept_stats = UserProfile.objects.values('department').annotate(
            count=Count('department')
        ).order_by('department')
        stats['by_department'] = {item['department']: item['count'] for item in dept_stats}
        
        # Statistiques générales
        stats['total'] = User.objects.count()
        stats['active'] = UserProfile.objects.filter(actif=True).count()
        stats['inactive'] = UserProfile.objects.filter(actif=False).count()
        
        return stats


class JournalActionService:
    """Service pour la gestion du journal d'actions"""
    
    @staticmethod
    def log_action(utilisateur, action, module, reference="", detail="", adresse_ip=None, user_agent=None):
        """Enregistre une action dans le journal"""
        return JournalActionModel.objects.create(
            utilisateur=utilisateur,
            action=action,
            module=module,
            reference=reference,
            detail=detail,
            adresse_ip=adresse_ip,
            user_agent=user_agent or ""
        )
    
    @staticmethod
    def creer_action(utilisateur, action, module, reference="", detail=""):
        """Alias pour log_action (compatibilité)"""
        return JournalActionService.log_action(
            utilisateur=utilisateur,
            action=action,
            module=module,
            reference=reference,
            detail=detail
        )
    
    @staticmethod
    def get_user_actions(user, limit=50):
        """Retourne les actions d'un utilisateur"""
        return JournalActionModel.objects.filter(
            utilisateur=user
        ).order_by('-date_heure')[:limit]
    
    @staticmethod
    def get_module_actions(module, limit=50):
        """Retourne les actions d'un module"""
        return JournalActionModel.objects.filter(
            module=module
        ).order_by('-date_heure')[:limit]
    
    @staticmethod
    def get_recent_actions(limit=20):
        """Retourne les actions récentes"""
        return JournalActionModel.objects.select_related(
            'utilisateur'
        ).order_by('-date_heure')[:limit]
    
    @staticmethod
    def get_recent(limit=50):
        """Récupère les actions récentes (compatibilité)"""
        return JournalActionRepository.get_recent(limit)
    
    @staticmethod
    def get_by_module(module, limit=50):
        """Récupère les actions pour un module (compatibilité)"""
        return JournalActionRepository.get_by_module(module, limit)


class UserSessionService:
    """Service pour gérer les sessions utilisateur"""
    
    @staticmethod
    def create_session(user, session_key, adresse_ip, user_agent=""):
        """Crée une nouvelle session utilisateur"""
        # Désactiver les anciennes sessions de cet utilisateur
        UserSessionService.deactivate_user_sessions(user)
        
        return UserSessionModel.objects.create(
            utilisateur=user,
            session_key=session_key,
            adresse_ip=adresse_ip,
            user_agent=user_agent
        )
    
    @staticmethod
    def deactivate_session(session_key):
        """Désactive une session spécifique"""
        UserSessionModel.objects.filter(
            session_key=session_key
        ).update(
            actif=False,
            date_fin=timezone.now()
        )
    
    @staticmethod
    def deactivate_user_sessions(user):
        """Désactive toutes les sessions d'un utilisateur"""
        UserSessionModel.objects.filter(
            utilisateur=user,
            actif=True
        ).update(
            actif=False,
            date_fin=timezone.now()
        )
    
    @staticmethod
    def get_active_sessions(user=None):
        """Retourne les sessions actives"""
        queryset = UserSessionModel.objects.filter(actif=True)
        
        if user:
            queryset = queryset.filter(utilisateur=user)
        
        return queryset.select_related('utilisateur').order_by('-date_debut')
    
    @staticmethod
    def get_session_count():
        """Retourne le nombre de sessions actives"""
        return UserSessionModel.objects.filter(actif=True).count()
    
    @staticmethod
    def cleanup_old_sessions():
        """Nettoie les anciennes sessions (plus de 24h)"""
        from datetime import timedelta
        
        cutoff_time = timezone.now() - timedelta(hours=24)
        UserSessionModel.objects.filter(
            date_debut__lt=cutoff_time,
            actif=True
        ).update(
            actif=False,
            date_fin=timezone.now()
        )


class SecurityService:
    """Service pour gérer la sécurité"""
    
    @staticmethod
    def log_security_event(user, event_type, details="", adresse_ip=None):
        """Enregistre un événement de sécurité"""
        JournalActionService.log_action(
            utilisateur=user,
            action=f"SÉCURITÉ: {event_type}",
            module="security",
            reference="",
            detail=details,
            adresse_ip=adresse_ip
        )
    
    @staticmethod
    def detect_suspicious_activity(user):
        """Détecte les activités suspectes"""
        suspicious = False
        reasons = []
        
        # Vérifier les connexions multiples
        active_sessions = UserSessionService.get_active_sessions(user)
        if active_sessions.count() > 3:
            suspicious = True
            reasons.append(f"Plus de 3 sessions actives: {active_sessions.count()}")
        
        # Vérifier les changements de rôle
        profile = getattr(user, 'userprofile', None)
        if profile and profile.role == 'super_admin' and not user.is_superuser:
            suspicious = True
            reasons.append("Rôle Super Admin sans être superutilisateur")
        
        return suspicious, reasons
    
    @staticmethod
    def enforce_session_limit(user, max_sessions=3):
        """Force la limite de sessions simultanées"""
        active_sessions = UserSessionService.get_active_sessions(user)
        
        if active_sessions.count() > max_sessions:
            # Désactiver les anciennes sessions
            old_sessions = active_sessions.order_by('date_debut')[
                :active_sessions.count() - max_sessions
            ]
            for session in old_sessions:
                UserSessionService.deactivate_session(session.session_key)
            
            return True
        
        return False
