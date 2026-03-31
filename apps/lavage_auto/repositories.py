from django.db.models import Sum, Count, Q
from datetime import date, datetime, timedelta
from apps.lavage_auto.models import CommandeAutoModel


class CommandeAutoRepository:
    """Repository pour les opérations sur les commandes auto"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les commandes auto"""
        return CommandeAutoModel.objects.all().select_related(
            'client', 'prestation', 'agence'
        ).order_by('date_heure')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une commande auto par son ID"""
        try:
            return CommandeAutoModel.objects.select_related(
                'client', 'prestation', 'agence'
            ).get(pk=pk)
        except CommandeAutoModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle commande auto"""
        return CommandeAutoModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une commande auto"""
        commande = CommandeAutoRepository.get_by_id(pk)
        if commande:
            for key, value in data.items():
                setattr(commande, key, value)
            commande.save()
        return commande
    
    @staticmethod
    def get_by_statut(statut):
        """Récupère les commandes par statut"""
        return CommandeAutoModel.objects.filter(
            statut=statut
        ).select_related('client', 'prestation').order_by('date_heure')
    
    @staticmethod
    def get_waiting():
        """Récupère les commandes en attente"""
        return CommandeAutoRepository.get_by_statut('attente')
    
    @staticmethod
    def get_in_progress():
        """Récupère les commandes en cours"""
        return CommandeAutoRepository.get_by_statut('en_cours')
    
    @staticmethod
    def get_completed():
        """Récupère les commandes terminées"""
        return CommandeAutoRepository.get_by_statut('termine')
    
    @staticmethod
    def get_today():
        """Récupère les commandes du jour"""
        today = date.today()
        return CommandeAutoModel.objects.filter(
            date_heure__date=today
        ).select_related('client', 'prestation').order_by('date_heure')
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        """Récupère les commandes sur une période"""
        return CommandeAutoModel.objects.filter(
            date_heure__date__gte=start_date,
            date_heure__date__lte=end_date
        ).select_related('client', 'prestation').order_by('-date_heure')
    
    @staticmethod
    def get_by_client(client_id):
        """Récupère les commandes d'un client"""
        return CommandeAutoModel.objects.filter(
            client_id=client_id
        ).select_related('prestation').order_by('-created_at')
    
    @staticmethod
    def search(query):
        """Recherche des commandes par référence, client ou véhicule"""
        return CommandeAutoModel.objects.filter(
            Q(reference__icontains=query) |
            Q(client__nom__icontains=query) |
            Q(vehicule__icontains=query) |
            Q(plaque__icontains=query)
        ).select_related('client', 'prestation').order_by('-created_at')
    
    @staticmethod
    def change_statut(pk, new_statut):
        """Change le statut d'une commande"""
        commande = CommandeAutoRepository.get_by_id(pk)
        if commande and new_statut in ['attente', 'en_cours', 'termine']:
            commande.statut = new_statut
            commande.save()
        return commande
    
    @staticmethod
    def get_chiffre_affaires(start_date=None, end_date=None):
        """Calcule le chiffre d'affaires"""
        query = CommandeAutoModel.objects.filter(statut='termine')
        if start_date:
            query = query.filter(date_heure__date__gte=start_date)
        if end_date:
            query = query.filter(date_heure__date__lte=end_date)
        
        result = query.aggregate(total=Sum('montant'))
        return result['total'] or 0
    
    @staticmethod
    def get_stats_by_period(days=7):
        """Statistiques des commandes sur les N derniers jours"""
        start_date = date.today() - timedelta(days=days)
        queryset = CommandeAutoModel.objects.filter(
            date_heure__date__gte=start_date
        )
        
        return {
            'total': queryset.count(),
            'waiting': queryset.filter(statut='attente').count(),
            'in_progress': queryset.filter(statut='en_cours').count(),
            'completed': queryset.filter(statut='termine').count(),
            'revenue': queryset.filter(statut='termine').aggregate(
                total=Sum('montant')
            )['total'] or 0
        }
