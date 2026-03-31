from django.db.models import Sum, Count, Q
from datetime import date, datetime, timedelta
from apps.lavage_meuble.models import CommandeDomicileModel, CommandeMagasinModel, ArticleMeubleModel


class CommandeDomicileRepository:
    """Repository pour les opérations sur les commandes domicile"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les commandes domicile"""
        return CommandeDomicileModel.objects.all().select_related(
            'client', 'agence'
        ).prefetch_related('articles').order_by('-created_at')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une commande domicile par son ID"""
        try:
            return CommandeDomicileModel.objects.select_related(
                'client', 'agence'
            ).prefetch_related('articles').get(pk=pk)
        except CommandeDomicileModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle commande domicile"""
        return CommandeDomicileModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une commande domicile"""
        commande = CommandeDomicileRepository.get_by_id(pk)
        if commande:
            for key, value in data.items():
                setattr(commande, key, value)
            commande.save()
        return commande
    
    @staticmethod
    def get_by_statut(statut):
        """Récupère les commandes par statut"""
        return CommandeDomicileModel.objects.filter(
            statut=statut
        ).select_related('client').order_by('-created_at')
    
    @staticmethod
    def get_planned():
        """Récupère les commandes planifiées"""
        return CommandeDomicileRepository.get_by_statut('planifie')
    
    @staticmethod
    def get_in_progress():
        """Récupère les commandes en cours"""
        return CommandeDomicileRepository.get_by_statut('en_cours')
    
    @staticmethod
    def get_completed():
        """Récupère les commandes terminées"""
        return CommandeDomicileRepository.get_by_statut('termine')
    
    @staticmethod
    def get_today():
        """Récupère les commandes du jour"""
        today = date.today()
        return CommandeDomicileModel.objects.filter(
            date_heure__date=today
        ).select_related('client').order_by('-date_heure')
    
    @staticmethod
    def get_by_client(client_id):
        """Récupère les commandes d'un client"""
        return CommandeDomicileModel.objects.filter(
            client_id=client_id
        ).order_by('-created_at')
    
    @staticmethod
    def change_statut(pk, new_statut):
        """Change le statut d'une commande"""
        commande = CommandeDomicileRepository.get_by_id(pk)
        if commande and new_statut in ['planifie', 'en_cours', 'termine']:
            commande.statut = new_statut
            commande.save()
        return commande


class CommandeMagasinRepository:
    """Repository pour les opérations sur les commandes magasin"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les commandes magasin"""
        return CommandeMagasinModel.objects.all().select_related(
            'client', 'agence'
        ).prefetch_related('articles').order_by('-created_at')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une commande magasin par son ID"""
        try:
            return CommandeMagasinModel.objects.select_related(
                'client', 'agence'
            ).prefetch_related('articles').get(pk=pk)
        except CommandeMagasinModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle commande magasin"""
        return CommandeMagasinModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une commande magasin"""
        commande = CommandeMagasinRepository.get_by_id(pk)
        if commande:
            for key, value in data.items():
                setattr(commande, key, value)
            commande.save()
        return commande
    
    @staticmethod
    def get_by_statut(statut):
        """Récupère les commandes par statut"""
        return CommandeMagasinModel.objects.filter(
            statut=statut
        ).select_related('client').order_by('-created_at')
    
    @staticmethod
    def get_deposed():
        """Récupère les commandes déposées"""
        return CommandeMagasinRepository.get_by_statut('depose')
    
    @staticmethod
    def get_cleaning():
        """Récupère les commandes en nettoyage"""
        return CommandeMagasinRepository.get_by_statut('nettoyage')
    
    @staticmethod
    def get_ready():
        """Récupère les commandes prêtes"""
        return CommandeMagasinRepository.get_by_statut('pret')
    
    @staticmethod
    def get_retrieved():
        """Récupère les commandes récupérées"""
        return CommandeMagasinRepository.get_by_statut('recupere')
    
    @staticmethod
    def get_today_deposits():
        """Récupère les dépôts du jour"""
        today = date.today()
        return CommandeMagasinModel.objects.filter(
            date_depot=today
        ).select_related('client').order_by('-created_at')
    
    @staticmethod
    def get_ready_today():
        """Récupère les commandes prêtes pour aujourd'hui"""
        today = date.today()
        return CommandeMagasinModel.objects.filter(
            date_prevue=today,
            statut__in=['depose', 'nettoyage']
        ).select_related('client').order_by('-created_at')
    
    @staticmethod
    def get_by_client(client_id):
        """Récupère les commandes d'un client"""
        return CommandeMagasinModel.objects.filter(
            client_id=client_id
        ).order_by('-created_at')
    
    @staticmethod
    def change_statut(pk, new_statut):
        """Change le statut d'une commande"""
        commande = CommandeMagasinRepository.get_by_id(pk)
        if commande and new_statut in ['depose', 'nettoyage', 'pret', 'recupere']:
            commande.statut = new_statut
            commande.save()
        return commande


class ArticleMeubleRepository:
    """Repository pour les opérations sur les articles meublé"""
    
    @staticmethod
    def get_all():
        """Récupère tous les articles meublé"""
        return ArticleMeubleModel.objects.all().select_related(
            'commande_dom', 'commande_mag', 'type_meuble', 'prestation'
        ).order_by('type_meuble__nom', 'prestation__nom')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un article meublé par son ID"""
        try:
            return ArticleMeubleModel.objects.select_related(
                'commande_dom', 'commande_mag', 'type_meuble', 'prestation'
            ).get(pk=pk)
        except ArticleMeubleModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée un nouvel article meublé"""
        return ArticleMeubleModel.objects.create(**data)
    
    @staticmethod
    def create_for_commande_domicile(commande_dom, articles_data):
        """Crée des articles pour une commande domicile"""
        articles = []
        for article_data in articles_data:
            article_data['commande_dom'] = commande_dom
            articles.append(ArticleMeubleRepository.create(article_data))
        return articles
    
    @staticmethod
    def create_for_commande_magasin(commande_mag, articles_data):
        """Crée des articles pour une commande magasin"""
        articles = []
        for article_data in articles_data:
            article_data['commande_mag'] = commande_mag
            articles.append(ArticleMeubleRepository.create(article_data))
        return articles
    
    @staticmethod
    def get_by_commande_domicile(commande_dom_id):
        """Récupère les articles d'une commande domicile"""
        return ArticleMeubleModel.objects.filter(
            commande_dom_id=commande_dom_id
        ).select_related('type_meuble', 'prestation').order_by('type_meuble__nom')
    
    @staticmethod
    def get_by_commande_magasin(commande_mag_id):
        """Récupère les articles d'une commande magasin"""
        return ArticleMeubleModel.objects.filter(
            commande_mag_id=commande_mag_id
        ).select_related('type_meuble', 'prestation').order_by('type_meuble__nom')
    
    @staticmethod
    def get_chiffre_affaires_domicile(start_date=None, end_date=None):
        """Calcule le chiffre d'affaires domicile"""
        query = CommandeDomicileModel.objects.filter(statut='termine')
        if start_date:
            query = query.filter(date_heure__date__gte=start_date)
        if end_date:
            query = query.filter(date_heure__date__lte=end_date)
        
        result = query.aggregate(total=Sum('montant_total'))
        return result['total'] or 0
    
    @staticmethod
    def get_chiffre_affaires_magasin(start_date=None, end_date=None):
        """Calcule le chiffre d'affaires magasin"""
        query = CommandeMagasinModel.objects.filter(statut='recupere')
        if start_date:
            query = query.filter(created_at__date__gte=start_date)
        if end_date:
            query = query.filter(created_at__date__lte=end_date)
        
        result = query.aggregate(total=Sum('montant_total'))
        return result['total'] or 0
