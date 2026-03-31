from django.db.models import Sum, Count, Q
from apps.clients.models import ClientModel


class ClientRepository:
    """Repository pour les opérations sur les clients"""
    
    @staticmethod
    def get_all():
        """Récupère tous les clients"""
        return ClientModel.objects.all().order_by('-created_at')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un client par son ID"""
        try:
            return ClientModel.objects.get(pk=pk)
        except ClientModel.DoesNotExist:
            return None
    
    @staticmethod
    def get_by_telephone(telephone):
        """Récupère un client par son téléphone"""
        try:
            return ClientModel.objects.get(telephone=telephone)
        except ClientModel.DoesNotExist:
            return None
    
    @staticmethod
    def get_or_create_by_telephone(telephone, defaults=None):
        """Récupère ou crée un client par téléphone"""
        if defaults is None:
            defaults = {}
        return ClientModel.objects.get_or_create(
            telephone=telephone,
            defaults=defaults
        )
    
    @staticmethod
    def create(data):
        """Crée un nouveau client"""
        return ClientModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un client"""
        client = ClientRepository.get_by_id(pk)
        if client:
            for key, value in data.items():
                setattr(client, key, value)
            client.save()
        return client
    
    @staticmethod
    def delete(pk):
        """Supprime un client"""
        client = ClientRepository.get_by_id(pk)
        if client:
            client.delete()
        return True
    
    @staticmethod
    def search(query):
        """Recherche des clients par nom ou téléphone"""
        return ClientModel.objects.filter(
            Q(nom__icontains=query) | Q(telephone__icontains=query)
        ).order_by('-created_at')
    
    @staticmethod
    def get_vip_clients():
        """Récupère les clients VIP (10+ commandes)"""
        return ClientModel.objects.annotate(
            nb_commandes=Count('commandes_auto') + Count('commandes_dom') + Count('commandes_mag')
        ).filter(nb_commandes__gte=10)
    
    @staticmethod
    def get_regular_clients():
        """Récupère les clients réguliers (3-9 commandes)"""
        return ClientModel.objects.annotate(
            nb_commandes=Count('commandes_auto') + Count('commandes_dom') + Count('commandes_mag')
        ).filter(nb_commandes__gte=3, nb_commandes__lt=10)
    
    @staticmethod
    def get_new_clients():
        """Récupère les nouveaux clients (0-2 commandes)"""
        return ClientModel.objects.annotate(
            nb_commandes=Count('commandes_auto') + Count('commandes_dom') + Count('commandes_mag')
        ).filter(nb_commandes__lt=3)
    
    @staticmethod
    def get_top_spenders(limit=10):
        """Récupère les clients qui ont le plus dépensé"""
        return ClientModel.objects.annotate(
            total_depense=Sum('commandes_auto__montant') + Sum('commandes_dom__montant_total') + Sum('commandes_mag__montant_total')
        ).filter(total_depense__isnull=False).order_by('-total_depense')[:limit]
