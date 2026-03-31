from django.db.models import Sum, Count, Q
from datetime import date, datetime, timedelta
from apps.caisse.models import TransactionModel, ClotureCaisseModel


class TransactionRepository:
    """Repository pour les opérations sur les transactions"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les transactions"""
        return TransactionModel.objects.all().select_related(
            'client', 'agence'
        ).order_by('-date_heure')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une transaction par son ID"""
        try:
            return TransactionModel.objects.select_related(
                'client', 'agence'
            ).get(pk=pk)
        except TransactionModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle transaction"""
        return TransactionModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une transaction"""
        transaction = TransactionRepository.get_by_id(pk)
        if transaction:
            for key, value in data.items():
                setattr(transaction, key, value)
            transaction.save()
        return transaction
    
    @staticmethod
    def get_by_type(type_transaction):
        """Récupère les transactions par type"""
        return TransactionModel.objects.filter(
            type_transaction=type_transaction
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def get_by_statut(statut):
        """Récupère les transactions par statut"""
        return TransactionModel.objects.filter(
            statut=statut
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def get_encashed():
        """Récupère les transactions encaissées"""
        return TransactionRepository.get_by_statut('encaisse')
    
    @staticmethod
    def get_pending():
        """Récupère les transactions en attente"""
        return TransactionRepository.get_by_statut('en_attente')
    
    @staticmethod
    def get_today():
        """Récupère les transactions du jour"""
        today = date.today()
        return TransactionModel.objects.filter(
            date_heure__date=today
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        """Récupère les transactions sur une période"""
        return TransactionModel.objects.filter(
            date_heure__date__gte=start_date,
            date_heure__date__lte=end_date
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def get_by_client(client_id):
        """Récupère les transactions d'un client"""
        return TransactionModel.objects.filter(
            client_id=client_id
        ).order_by('-date_heure')
    
    @staticmethod
    def get_by_mode_paiement(mode_paiement):
        """Récupère les transactions par mode de paiement"""
        return TransactionModel.objects.filter(
            mode_paiement=mode_paiement
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def search(query):
        """Recherche des transactions par référence ou libellé"""
        return TransactionModel.objects.filter(
            Q(reference__icontains=query) |
            Q(libelle_service__icontains=query)
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def encash(pk):
        """Encaisse une transaction"""
        transaction = TransactionRepository.get_by_id(pk)
        if transaction:
            transaction.statut = 'encaisse'
            transaction.save()
        return transaction
    
    @staticmethod
    def cancel(pk):
        """Annule une transaction"""
        transaction = TransactionRepository.get_by_id(pk)
        if transaction:
            transaction.statut = 'annule'
            transaction.save()
        return transaction
    
    @staticmethod
    def get_daily_totals(date_target=None):
        """Calcule les totaux quotidiens par mode de paiement"""
        if date_target is None:
            date_target = date.today()
        
        queryset = TransactionModel.objects.filter(
            date_heure__date=date_target,
            statut='encaisse'
        )
        
        totals = {}
        for mode in ['especes', 'bankily', 'masrivi', 'credit']:
            total = queryset.filter(mode_paiement=mode).aggregate(
                total=Sum('montant')
            )['total'] or 0
            totals[mode] = total
        
        return totals
    
    @staticmethod
    def get_monthly_totals(year, month):
        """Calcule les totaux mensuels"""
        return TransactionModel.objects.filter(
            date_heure__year=year,
            date_heure__month=month,
            statut='encaisse'
        ).aggregate(
            total=Sum('montant'),
            count=Count('id')
        )


class ClotureCaisseRepository:
    """Repository pour les opérations sur les clôtures de caisse"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les clôtures de caisse"""
        return ClotureCaisseModel.objects.all().select_related(
            'cloture_par'
        ).order_by('-date')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une clôture par son ID"""
        try:
            return ClotureCaisseModel.objects.select_related('cloture_par').get(pk=pk)
        except ClotureCaisseModel.DoesNotExist:
            return None
    
    @staticmethod
    def get_by_date(date_target):
        """Récupère une clôture par date"""
        try:
            return ClotureCaisseModel.objects.select_related('cloture_par').get(date=date_target)
        except ClotureCaisseModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle clôture"""
        return ClotureCaisseModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une clôture"""
        cloture = ClotureCaisseRepository.get_by_id(pk)
        if cloture:
            for key, value in data.items():
                setattr(cloture, key, value)
            cloture.save()
        return cloture
    
    @staticmethod
    def create_daily_closure(date_target, user):
        """Crée une clôture quotidienne"""
        # Vérifier si la clôture existe déjà
        existing = ClotureCaisseRepository.get_by_date(date_target)
        if existing:
            return existing
        
        # Calculer les totaux de la journée
        totals = TransactionRepository.get_daily_totals(date_target)
        
        return ClotureCaisseRepository.create({
            'date': date_target,
            'total_especes': totals['especes'],
            'total_bankily': totals['bankily'],
            'total_masrivi': totals['masrivi'],
            'total_credit': totals['credit'],
            'cloture_par': user
        })
    
    @staticmethod
    def get_monthly_closures(year, month):
        """Récupère les clôtures d'un mois"""
        return ClotureCaisseModel.objects.filter(
            date__year=year,
            date__month=month
        ).select_related('cloture_par').order_by('date')
    
    @staticmethod
    def is_closed(date_target):
        """Vérifie si une journée est clôturée"""
        return ClotureCaisseModel.objects.filter(date=date_target).exists()
