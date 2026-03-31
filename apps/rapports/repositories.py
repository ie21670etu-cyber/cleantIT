from django.db.models import Sum, Count, Q
from datetime import date, datetime, timedelta
from apps.rapports.models import ObjectifModel


class ObjectifRepository:
    """Repository pour les opérations sur les objectifs"""
    
    @staticmethod
    def get_all():
        """Récupère tous les objectifs"""
        return ObjectifModel.objects.all().order_by('-annee', '-mois')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un objectif par son ID"""
        try:
            return ObjectifModel.objects.get(pk=pk)
        except ObjectifModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée un nouvel objectif"""
        return ObjectifModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un objectif"""
        objectif = ObjectifRepository.get_by_id(pk)
        if objectif:
            for key, value in data.items():
                setattr(objectif, key, value)
            objectif.save()
        return objectif
    
    @staticmethod
    def get_by_month_year(month, year):
        """Récupère un objectif par mois et année"""
        try:
            return ObjectifModel.objects.get(mois=month, annee=year)
        except ObjectifModel.DoesNotExist:
            return None
    
    @staticmethod
    def get_current_month():
        """Récupère l'objectif du mois en cours"""
        today = date.today()
        return ObjectifRepository.get_by_month_year(today.month, today.year)
    
    @staticmethod
    def get_year_objectifs(year):
        """Récupère les objectifs d'une année"""
        return ObjectifModel.objects.filter(
            annee=year
        ).order_by('mois')
    
    @staticmethod
    def create_or_update_month(month, year, data):
        """Crée ou met à jour un objectif mensuel"""
        objectif, created = ObjectifModel.objects.get_or_create(
            mois=month,
            annee=year,
            defaults=data
        )
        if not created:
            for key, value in data.items():
                setattr(objectif, key, value)
            objectif.save()
        return objectif
    
    @staticmethod
    def get_progress_stats(objectif):
        """Calcule les statistiques de progression pour un objectif"""
        from apps.lavage_auto.repositories import CommandeAutoRepository
        from apps.lavage_meuble.repositories import ArticleMeubleRepository
        
        # Calculer le premier et dernier jour du mois
        first_day = date(objectif.annee, objectif.mois, 1)
        if objectif.mois == 12:
            last_day = date(objectif.annee + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = date(objectif.annee, objectif.mois + 1, 1) - timedelta(days=1)
        
        # Calculer les réalisations
        real_auto = CommandeAutoRepository.get_chiffre_affaires(first_day, last_day)
        real_domicile = ArticleMeubleRepository.get_chiffre_affaires_domicile(first_day, last_day)
        real_magasin = ArticleMeubleRepository.get_chiffre_affaires_magasin(first_day, last_day)
        
        total_objectif = objectif.objectif_total
        total_realise = real_auto + real_domicile + real_magasin
        
        return {
            'objectif_auto': objectif.objectif_auto,
            'objectif_domicile': objectif.objectif_domicile,
            'objectif_magasin': objectif.objectif_magasin,
            'objectif_total': total_objectif,
            'realise_auto': real_auto,
            'realise_domicile': real_domicile,
            'realise_magasin': real_magasin,
            'realise_total': total_realise,
            'progression_auto': (real_auto / objectif.objectif_auto * 100) if objectif.objectif_auto > 0 else 0,
            'progression_domicile': (real_domicile / objectif.objectif_domicile * 100) if objectif.objectif_domicile > 0 else 0,
            'progression_magasin': (real_magasin / objectif.objectif_magasin * 100) if objectif.objectif_magasin > 0 else 0,
            'progression_total': (total_realise / total_objectif * 100) if total_objectif > 0 else 0,
        }
