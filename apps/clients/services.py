from django.db.models import Sum, Count, Q
from datetime import date
from .repositories import ClientRepository
from apps.core.services import JournalActionService


class ClientService:
    """Service pour la gestion des clients"""
    
    @staticmethod
    def create_client(data, utilisateur=None):
        """Crée un nouveau client"""
        client = ClientRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création de client",
                module="clients",
                reference=str(client.id),
                detail=f"Création du client {client.nom} - {client.telephone}"
            )
        
        return client
    
    @staticmethod
    def get_all():
        """Récupère tous les clients"""
        return ClientRepository.get_all()
    
    @staticmethod
    def search_clients(search):
        """Recherche des clients"""
        return ClientRepository.search(search)
    
    @staticmethod
    def get_clients_by_fidelity(fidelity):
        """Récupère les clients par niveau de fidélité"""
        return ClientRepository.get_by_fidelity(fidelity)
    
    @staticmethod
    def update_client(pk, data, utilisateur=None):
        """Met à jour un client"""
        client = ClientRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and client:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification de client",
                module="clients",
                reference=str(client.id),
                detail=f"Modification du client {client.nom}"
            )
        
        return client
    
    @staticmethod
    def delete_client(pk, utilisateur=None):
        """Supprime un client"""
        client = ClientRepository.get_by_id(pk)
        if client:
            ClientRepository.delete(pk)
            
            # Journaliser l'action
            if utilisateur:
                JournalActionService.log_action(
                    utilisateur=utilisateur,
                    action="Suppression de client",
                    module="clients",
                    reference=str(pk),
                    detail=f"Suppression du client {client.nom}"
                )
        
        return True
    
    @staticmethod
    def get_or_create_client(telephone, defaults=None, utilisateur=None):
        """Récupère ou crée un client par téléphone"""
        if defaults is None:
            defaults = {}
        
        client, created = ClientRepository.get_or_create_by_telephone(
            telephone, defaults
        )
        
        # Journaliser si création
        if utilisateur and created:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création automatique de client",
                module="clients",
                reference=str(client.id),
                detail=f"Création automatique du client {client.telephone}"
            )
        
        return client, created
    
    @staticmethod
    def search_clients(query):
        """Recherche des clients"""
        return ClientRepository.search(query)
    
    @staticmethod
    def get_client_stats():
        """Statistiques des clients"""
        total = ClientRepository.get_all().count()
        vip = ClientRepository.get_vip_clients().count()
        reguliers = ClientRepository.get_regular_clients().count()
        nouveaux = ClientRepository.get_new_clients().count()
        
        return {
            'total': total,
            'vip': vip,
            'reguliers': reguliers,
            'nouveaux': nouveaux,
            'pourcentage_vip': (vip / total * 100) if total > 0 else 0,
            'pourcentage_reguliers': (reguliers / total * 100) if total > 0 else 0,
            'pourcentage_nouveaux': (nouveaux / total * 100) if total > 0 else 0,
        }
    
    @staticmethod
    def get_top_clients(limit=10):
        """Récupère les meilleurs clients"""
        return ClientRepository.get_top_spenders(limit)
    
    @staticmethod
    def get_client_fidelity(client):
        """Détermine le niveau de fidélité d'un client"""
        nb_commandes = client.nb_commandes
        if nb_commandes >= 10:
            return 'VIP'
        elif nb_commandes >= 3:
            return 'Régulier'
        else:
            return 'Nouveau'
    
    @staticmethod
    def get_client_total_spent(client):
        """Calcule le total dépensé par un client"""
        return client.total_depense
    
    @staticmethod
    def get_client_commandes_history(client):
        """Récupère l'historique des commandes d'un client"""
        commandes = []
        
        # Commandes auto
        if hasattr(client, 'commandes_auto'):
            for cmd in client.commandes_auto.all():
                commandes.append({
                    'type': 'auto',
                    'reference': cmd.reference,
                    'date': cmd.date_heure,
                    'montant': cmd.montant,
                    'statut': cmd.statut,
                    'libelle': f"{cmd.prestation.nom} - {cmd.vehicule}"
                })
        
        # Commandes domicile
        if hasattr(client, 'commandes_dom'):
            for cmd in client.commandes_dom.all():
                commandes.append({
                    'type': 'domicile',
                    'reference': cmd.reference,
                    'date': cmd.date_heure,
                    'montant': cmd.montant_total,
                    'statut': cmd.statut,
                    'libelle': f"Service domicile - {cmd.adresse}"
                })
        
        # Commandes magasin
        if hasattr(client, 'commandes_mag'):
            for cmd in client.commandes_mag.all():
                commandes.append({
                    'type': 'magasin',
                    'reference': cmd.reference,
                    'date': cmd.created_at,
                    'montant': cmd.montant_total,
                    'statut': cmd.statut,
                    'libelle': f"Dépôt {cmd.date_depot} - Retrait {cmd.date_prevue}"
                })
        
        # Trier par date
        commandes.sort(key=lambda x: x['date'], reverse=True)
        
        return commandes
