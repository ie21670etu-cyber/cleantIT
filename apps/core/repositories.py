from django.db import models
from apps.core.models import AgenceModel, UserProfile, JournalActionModel


class AgenceRepository:
    """Repository pour les opérations sur les agences"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les agences actives"""
        return AgenceModel.objects.filter(actif=True)
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une agence par son ID"""
        try:
            return AgenceModel.objects.get(pk=pk, actif=True)
        except AgenceModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle agence"""
        return AgenceModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une agence"""
        agence = AgenceRepository.get_by_id(pk)
        if agence:
            for key, value in data.items():
                setattr(agence, key, value)
            agence.save()
        return agence
    
    @staticmethod
    def delete(pk):
        """Supprime (désactive) une agence"""
        agence = AgenceRepository.get_by_id(pk)
        if agence:
            agence.actif = False
            agence.save()
        return agence


class UserProfileRepository:
    """Repository pour les opérations sur les profils utilisateurs"""
    
    @staticmethod
    def get_by_user(user):
        """Récupère le profil d'un utilisateur"""
        try:
            return UserProfile.objects.get(user=user)
        except UserProfile.DoesNotExist:
            return None
    
    @staticmethod
    def create_or_update(user, role, agence=None):
        """Crée ou met à jour le profil utilisateur"""
        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={'role': role, 'agence': agence}
        )
        if not created:
            profile.role = role
            profile.agence = agence
            profile.save()
        return profile


class JournalActionRepository:
    """Repository pour les opérations sur le journal d'actions"""
    
    @staticmethod
    def create(utilisateur, action, module, reference="", detail=""):
        """Crée une entrée dans le journal"""
        return JournalActionModel.objects.create(
            utilisateur=utilisateur,
            action=action,
            module=module,
            reference=reference,
            detail=detail
        )
    
    @staticmethod
    def get_recent(limit=50):
        """Récupère les actions récentes"""
        return JournalActionModel.objects.order_by('-date_heure')[:limit]
    
    @staticmethod
    def get_by_module(module, limit=50):
        """Récupère les actions pour un module spécifique"""
        return JournalActionModel.objects.filter(
            module=module
        ).order_by('-date_heure')[:limit]
