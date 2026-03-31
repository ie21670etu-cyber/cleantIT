from datetime import date
from .repositories import ObjectifRepository
from apps.core.services import JournalActionService


class ObjectifService:
    """Service pour la gestion des objectifs"""
    
    @staticmethod
    def create_objectif(data, utilisateur=None):
        """Crée un nouvel objectif"""
        objectif = ObjectifRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création d'objectif",
                module="rapports",
                reference=str(objectif.id),
                detail=f"Objectif {objectif.mois}/{objectif.annee}: {objectif.objectif_total} MRU"
            )
        
        return objectif
    
    @staticmethod
    def update_objectif(pk, data, utilisateur=None):
        """Met à jour un objectif"""
        objectif = ObjectifRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and objectif:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification d'objectif",
                module="rapports",
                reference=str(objectif.id),
                detail=f"Objectif {objectif.mois}/{objectif.annee}: {objectif.objectif_total} MRU"
            )
        
        return objectif
    
    @staticmethod
    def get_current_objectif():
        """Récupère l'objectif du mois en cours"""
        return ObjectifRepository.get_current_month()
    
    @staticmethod
    def get_year_objectifs(year):
        """Récupère les objectifs d'une année"""
        return ObjectifRepository.get_year_objectifs(year)
    
    @staticmethod
    def create_or_update_month_objectif(month, year, data, utilisateur=None):
        """Crée ou met à jour un objectif mensuel"""
        objectif = ObjectifRepository.create_or_update_month(month, year, data)
        
        # Journaliser si création
        created = not ObjectifRepository.get_by_month_year(month, year)
        if utilisateur and created:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création d'objectif mensuel",
                module="rapports",
                reference=str(objectif.id),
                detail=f"Objectif {month}/{year}: {objectif.objectif_total} MRU"
            )
        
        return objectif
    
    @staticmethod
    def get_progress_stats(objectif):
        """Calcule les statistiques de progression pour un objectif"""
        return ObjectifRepository.get_progress_stats(objectif)
    
    @staticmethod
    def get_current_month_progress():
        """Progression du mois en cours"""
        current_objectif = ObjectifService.get_current_objectif()
        if current_objectif:
            return ObjectifService.get_progress_stats(current_objectif)
        return None


class RapportService:
    """Service pour la génération de rapports"""
    
    @staticmethod
    def get_global_stats():
        """Statistiques globales"""
        from apps.lavage_auto.services import CommandeAutoService
        from apps.lavage_meuble.services import CommandeDomicileService, CommandeMagasinService
        from apps.clients.services import ClientService
        from apps.employes.services import PointageService
        from apps.caisse.services import TransactionService
        
        today = date.today()
        
        # Stats commandes auto
        auto_stats = CommandeAutoService.get_stats()
        
        # Stats clients
        client_stats = ClientService.get_client_stats()
        
        # Stats employés
        pointage_stats = PointageService.get_daily_stats()
        
        # Stats caisse
        caisse_stats = TransactionService.get_stats()
        
        # Alertes meublé
        alertes_magasin = CommandeMagasinService.get_alertes_retrait().count()
        
        return {
            'date': today,
            'commandes_auto': auto_stats,
            'clients': client_stats,
            'employes': pointage_stats,
            'caisse': caisse_stats,
            'alertes_magasin': alertes_magasin,
            'chiffre_affaires_jour': caisse_stats['total_general'],
            'objectif_jour': 500000,  # TODO: Récupérer depuis les objectifs
            'progression_jour': (caisse_stats['total_general'] / 500000 * 100) if 500000 > 0 else 0
        }
    
    @staticmethod
    def get_ventes_stats(start_date=None, end_date=None):
        """Statistiques des ventes"""
        from apps.lavage_auto.services import CommandeAutoService
        from apps.lavage_meuble.repositories import ArticleMeubleRepository
        
        # CA Lavage auto
        ca_auto = CommandeAutoService.get_chiffre_affaires_period(start_date, end_date)
        
        # CA Domicile
        ca_domicile = ArticleMeubleRepository.get_chiffre_affaires_domicile(start_date, end_date)
        
        # CA Magasin
        ca_magasin = ArticleMeubleRepository.get_chiffre_affaires_magasin(start_date, end_date)
        
        total_general = ca_auto + ca_domicile + ca_magasin
        
        return {
            'ca_auto': ca_auto,
            'ca_domicile': ca_domicile,
            'ca_magasin': ca_magasin,
            'total_general': total_general,
            'pourcentage_auto': (ca_auto / total_general * 100) if total_general > 0 else 0,
            'pourcentage_domicile': (ca_domicile / total_general * 100) if total_general > 0 else 0,
            'pourcentage_magasin': (ca_magasin / total_general * 100) if total_general > 0 else 0,
            'start_date': start_date,
            'end_date': end_date
        }
    
    @staticmethod
    def get_clients_stats():
        """Statistiques des clients"""
        from apps.clients.services import ClientService
        
        return ClientService.get_client_stats()
    
    @staticmethod
    def get_employes_stats():
        """Statistiques des employés"""
        from apps.employes.services import EmployeService, PointageService, CongeService
        
        return {
            'employes': EmployeService.get_employe_stats(),
            'pointage': PointageService.get_daily_stats(),
            'conges': CongeService.get_conge_stats()
        }
    
    @staticmethod
    def get_caisse_stats(year, month):
        """Statistiques de caisse pour un mois"""
        from apps.caisse.services import ClotureCaisseService
        
        return ClotureCaisseService.get_monthly_stats(year, month)
    
    @staticmethod
    def get_objectifs_progression():
        """Progression des objectifs"""
        current_progress = ObjectifService.get_current_month_progress()
        
        if current_progress:
            return {
                'objectif': current_progress['objectif_total'],
                'realise': current_progress['realise_total'],
                'progression': current_progress['progression_total'],
                'reste': current_progress['objectif_total'] - current_progress['realise_total'],
                'details': {
                    'auto': {
                        'objectif': current_progress['objectif_auto'],
                        'realise': current_progress['realise_auto'],
                        'progression': current_progress['progression_auto']
                    },
                    'domicile': {
                        'objectif': current_progress['objectif_domicile'],
                        'realise': current_progress['realise_domicile'],
                        'progression': current_progress['progression_domicile']
                    },
                    'magasin': {
                        'objectif': current_progress['objectif_magasin'],
                        'realise': current_progress['realise_magasin'],
                        'progression': current_progress['progression_magasin']
                    }
                }
            }
        
        return None
