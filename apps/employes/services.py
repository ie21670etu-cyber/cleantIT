from datetime import date, timedelta
from django.db.models import Sum, Count
from .repositories import EmployeRepository, PointageRepository, CongeRepository
from apps.core.services import JournalActionService


class EmployeService:
    """Service pour la gestion des employés"""
    
    @staticmethod
    def create_employe(data, utilisateur=None):
        """Crée un nouvel employé"""
        employe = EmployeRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création d'employé",
                module="employes",
                reference=str(employe.id),
                detail=f"Création de l'employé {employe.nom_complet}"
            )
        
        return employe
    
    @staticmethod
    def get_all():
        """Récupère tous les employés actifs"""
        return EmployeRepository.get_all()
    
    @staticmethod
    def get_employes_by_role(role):
        """Récupère les employés par rôle"""
        return EmployeRepository.get_by_role(role)
    
    @staticmethod
    def search_employes(search):
        """Recherche des employés"""
        return EmployeRepository.search(search)
    
    @staticmethod
    def update_employe(pk, data, utilisateur=None):
        """Met à jour un employé"""
        employe = EmployeRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and employe:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification d'employé",
                module="employes",
                reference=str(employe.id),
                detail=f"Modification de l'employé {employe.nom_complet}"
            )
        
        return employe
    
    @staticmethod
    def delete_employe(pk, utilisateur=None):
        """Supprime un employé"""
        employe = EmployeRepository.delete(pk)
        
        # Journaliser l'action
        if utilisateur and employe:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Suppression d'employé",
                module="employes",
                reference=str(pk),
                detail=f"Suppression de l'employé {employe.nom_complet}"
            )
        
        return employe
    
    @staticmethod
    def search_employes(query):
        """Recherche des employés"""
        return EmployeRepository.search(query)
    
    @staticmethod
    def get_employes_by_role(role):
        """Récupère les employés par rôle"""
        return EmployeRepository.get_by_role(role)
    
    @staticmethod
    def get_employe_stats():
        """Statistiques des employés"""
        total = EmployeRepository.get_all().count()
        auto = EmployeRepository.get_auto_employees().count()
        meuble = EmployeRepository.get_meuble_employees().count()
        polyvalent = EmployeRepository.get_polyvalent_employees().count()
        
        return {
            'total': total,
            'auto': auto,
            'meuble': meuble,
            'polyvalent': polyvalent,
            'pourcentage_auto': (auto / total * 100) if total > 0 else 0,
            'pourcentage_meuble': (meuble / total * 100) if total > 0 else 0,
            'pourcentage_polyvalent': (polyvalent / total * 100) if total > 0 else 0,
        }


class PointageService:
    """Service pour la gestion des pointages"""
    
    @staticmethod
    def create_pointage(data, utilisateur=None):
        """Crée un nouveau pointage"""
        pointage = PointageRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Pointage",
                module="employes",
                reference=str(pointage.id),
                detail=f"Pointage {pointage.get_statut_display()} pour {pointage.employe.nom_complet}"
            )
        
        return pointage
    
    @staticmethod
    def update_pointage(pk, data, utilisateur=None):
        """Met à jour un pointage"""
        pointage = PointageRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and pointage:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification de pointage",
                module="employes",
                reference=str(pointage.id),
                detail=f"Modification du pointage de {pointage.employe.nom_complet}"
            )
        
        return pointage
    
    @staticmethod
    def get_today_pointages():
        """Récupère les pointages du jour"""
        return PointageRepository.get_today_pointages()
    
    @staticmethod
    def get_present_employees():
        """Récupère les employés présents aujourd'hui"""
        return PointageRepository.get_present_today()
    
    @staticmethod
    def get_absent_employees():
        """Récupère les employés absents aujourd'hui"""
        return PointageRepository.get_absent_today()
    
    @staticmethod
    def get_month_pointages(year, month):
        """Récupère les pointages d'un mois"""
        return PointageRepository.get_month_pointages(year, month)
    
    @staticmethod
    def calculate_monthly_hours(employe_id, year, month):
        """Calcule les heures travaillées dans un mois"""
        pointages = PointageRepository.get_employe_pointages(
            employe_id,
            date(year, month, 1),
            date(year, month + 1, 1) - timedelta(days=1) if month < 12 else date(year + 1, 1, 1) - timedelta(days=1)
        )
        
        total_hours = sum(p.heures_travaillees for p in pointages if p.statut == 'present')
        return total_hours
    
    @staticmethod
    def get_daily_stats():
        """Statistiques quotidiennes des pointages"""
        today = date.today()
        pointages = PointageRepository.get_today_pointages()
        
        presents = pointages.filter(statut='present').count()
        absents = pointages.filter(statut='absent').count()
        conges = pointages.filter(statut='conge').count()
        
        total_employes = EmployeRepository.get_all().count()
        
        return {
            'date': today,
            'presents': presents,
            'absents': absents,
            'conges': conges,
            'total': total_employes,
            'taux_presence': (presents / total_employes * 100) if total_employes > 0 else 0,
            'presents_list': PointageRepository.get_present_today(),
            'absents_list': PointageRepository.get_absent_today(),
        }
    
    @staticmethod
    def get_pointages_today():
        """Récupère les pointages du jour"""
        return PointageRepository.get_present_today()


class CongeService:
    """Service pour la gestion des congés"""
    
    @staticmethod
    def create_conge(data, utilisateur=None):
        """Crée une nouvelle demande de congé"""
        conge = CongeRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Demande de congé",
                module="employes",
                reference=str(conge.id),
                detail=f"Demande de congé {conge.get_type_conge_display()} pour {conge.employe.nom_complet}"
            )
        
        return conge
    
    @staticmethod
    def approve_conge(pk, utilisateur=None):
        """Approuve un congé"""
        conge = CongeRepository.approve_conge(pk)
        
        # Journaliser l'action
        if utilisateur and conge:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Approbation de congé",
                module="employes",
                reference=str(conge.id),
                detail=f"Approbation du congé de {conge.employe.nom_complet}"
            )
        
        return conge
    
    @staticmethod
    def refuse_conge(pk, utilisateur=None):
        """Refuse un congé"""
        conge = CongeRepository.refuse_conge(pk)
        
        # Journaliser l'action
        if utilisateur and conge:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Refus de congé",
                module="employes",
                reference=str(conge.id),
                detail=f"Refus du congé de {conge.employe.nom_complet}"
            )
        
        return conge
    
    @staticmethod
    def get_pending_conges():
        """Récupère les congés en attente"""
        return CongeRepository.get_pending_conges()
    
    @staticmethod
    def get_current_conges():
        """Récupère les congés en cours"""
        return CongeRepository.get_current_conges()
    
    @staticmethod
    def get_conge_stats():
        """Statistiques des congés"""
        pending = CongeRepository.get_pending_conges().count()
        approved = CongeRepository.get_approved_conges().count()
        current = CongeRepository.get_current_conges().count()
        
        return {
            'en_attente': pending,
            'approuves': approved,
            'en_cours': current,
        }
