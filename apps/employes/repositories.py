from django.db.models import Sum, Count, Q
from datetime import date, timedelta
from apps.employes.models import EmployeModel, PointageModel, CongeModel


class EmployeRepository:
    """Repository pour les opérations sur les employés"""
    
    @staticmethod
    def get_all():
        """Récupère tous les employés actifs"""
        return EmployeModel.objects.filter(actif=True).order_by('nom_complet')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un employé par son ID"""
        try:
            return EmployeModel.objects.get(pk=pk, actif=True)
        except EmployeModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée un nouvel employé"""
        return EmployeModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un employé"""
        employe = EmployeRepository.get_by_id(pk)
        if employe:
            for key, value in data.items():
                setattr(employe, key, value)
            employe.save()
        return employe
    
    @staticmethod
    def delete(pk):
        """Supprime (désactive) un employé"""
        employe = EmployeRepository.get_by_id(pk)
        if employe:
            employe.actif = False
            employe.save()
        return employe
    
    @staticmethod
    def search(query):
        """Recherche des employés par nom ou téléphone"""
        return EmployeModel.objects.filter(
            Q(nom_complet__icontains=query) | Q(telephone__icontains=query),
            actif=True
        ).order_by('nom_complet')
    
    @staticmethod
    def get_by_role(role):
        """Récupère les employés par rôle"""
        return EmployeModel.objects.filter(role=role, actif=True).order_by('nom_complet')
    
    @staticmethod
    def get_auto_employees():
        """Récupère les employés lavage auto"""
        return EmployeRepository.get_by_role('auto')
    
    @staticmethod
    def get_meuble_employees():
        """Récupère les employés lavage meublé"""
        return EmployeRepository.get_by_role('meuble')
    
    @staticmethod
    def get_polyvalent_employees():
        """Récupère les employés polyvalents"""
        return EmployeRepository.get_by_role('polyvalent')


class PointageRepository:
    """Repository pour les opérations sur les pointages"""
    
    @staticmethod
    def get_all():
        """Récupère tous les pointages"""
        return PointageModel.objects.all().order_by('-date')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un pointage par son ID"""
        try:
            return PointageModel.objects.get(pk=pk)
        except PointageModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée un nouveau pointage"""
        return PointageModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un pointage"""
        pointage = PointageRepository.get_by_id(pk)
        if pointage:
            for key, value in data.items():
                setattr(pointage, key, value)
            pointage.save()
        return pointage
    
    @staticmethod
    def get_today_pointages():
        """Récupère les pointages du jour"""
        today = date.today()
        return PointageModel.objects.filter(date=today).order_by('employe__nom_complet')
    
    @staticmethod
    def get_employe_pointages(employe_id, start_date=None, end_date=None):
        """Récupère les pointages d'un employé"""
        query = PointageModel.objects.filter(employe_id=employe_id)
        if start_date:
            query = query.filter(date__gte=start_date)
        if end_date:
            query = query.filter(date__lte=end_date)
        return query.order_by('-date')
    
    @staticmethod
    def get_month_pointages(year, month):
        """Récupère les pointages d'un mois"""
        return PointageModel.objects.filter(
            date__year=year,
            date__month=month
        ).order_by('-date', 'employe__nom_complet')
    
    @staticmethod
    def get_present_today():
        """Récupère les employés présents aujourd'hui"""
        today = date.today()
        return PointageModel.objects.filter(
            date=today,
            statut='present'
        ).select_related('employe')
    
    @staticmethod
    def get_absent_today():
        """Récupère les employés absents aujourd'hui"""
        today = date.today()
        return PointageModel.objects.filter(
            date=today,
            statut='absent'
        ).select_related('employe')


class CongeRepository:
    """Repository pour les opérations sur les congés"""
    
    @staticmethod
    def get_all():
        """Récupère tous les congés"""
        return CongeModel.objects.all().order_by('-date_debut')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un congé par son ID"""
        try:
            return CongeModel.objects.get(pk=pk)
        except CongeModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle demande de congé"""
        return CongeModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un congé"""
        conge = CongeRepository.get_by_id(pk)
        if conge:
            for key, value in data.items():
                setattr(conge, key, value)
            conge.save()
        return conge
    
    @staticmethod
    def get_pending_conges():
        """Récupère les congés en attente"""
        return CongeModel.objects.filter(statut='en_attente').order_by('date_debut')
    
    @staticmethod
    def get_approved_conges():
        """Récupère les congés approuvés"""
        return CongeModel.objects.filter(statut='approuve').order_by('-date_debut')
    
    @staticmethod
    def get_employe_conges(employe_id):
        """Récupère les congés d'un employé"""
        return CongeModel.objects.filter(employe_id=employe_id).order_by('-date_debut')
    
    @staticmethod
    def get_current_conges():
        """Récupère les congés en cours"""
        today = date.today()
        return CongeModel.objects.filter(
            statut='approuve',
            date_debut__lte=today,
            date_fin__gte=today
        ).select_related('employe')
    
    @staticmethod
    def approve_conge(pk):
        """Approuve un congé"""
        conge = CongeRepository.get_by_id(pk)
        if conge:
            conge.statut = 'approuve'
            conge.save()
        return conge
    
    @staticmethod
    def refuse_conge(pk):
        """Refuse un congé"""
        conge = CongeRepository.get_by_id(pk)
        if conge:
            conge.statut = 'refuse'
            conge.save()
        return conge
