from datetime import date
from .repositories import CommandeAutoRepository
from apps.clients.services import ClientService
from apps.caisse.repositories import TransactionRepository
from apps.core.services import JournalActionService
from apps.tarifs.models import PrestationAutoModel


class CommandeAutoService:
    """Service pour la gestion des commandes auto"""
    
    @staticmethod
    def creer_commande(data, utilisateur=None):
        """Crée une nouvelle commande auto"""
        # Récupérer ou créer le client
        client, created = ClientService.get_or_create_client(
            data['telephone'],
            defaults={'nom': data.get('nom', '')}
        )
        
        # Récupérer la prestation
        try:
            prestation = PrestationAutoModel.objects.get(id=data['prestation'])
        except PrestationAutoModel.DoesNotExist:
            raise ValueError('Prestation invalide')
        
        # Créer la commande
        commande_data = {
            'client': client,
            'prestation': prestation,
            'vehicule': data['vehicule'],
            'date_heure': data.get('date_heure', date.today()),
            'mode_paiement': data.get('mode_paiement', 'especes'),
            'notes': data.get('notes', ''),
        }
        
        commande = CommandeAutoRepository.create(commande_data)
        
        # Créer la transaction
        TransactionRepository.create({
            'reference': commande.reference,
            'type_transaction': 'complet',
            'client': client,
            'libelle_service': f"Lavage auto - {commande.prestation.nom}",
            'montant': commande.montant,
            'mode_paiement': commande.mode_paiement,
            'statut': 'en_attente' if commande.statut != 'termine' else 'encaisse'
        })
        
        # Journaliser l'action
        if utilisateur:
            action = "Création de commande auto"
            if created:
                action += " avec nouveau client"
            
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action=action,
                module="lavage_auto",
                reference=commande.reference,
                detail=f"Commande {commande.reference} pour {client.nom}"
            )
        
        return commande
    
    @staticmethod
    def changer_statut(pk, utilisateur=None):
        """Change le statut d'une commande auto"""
        commande = CommandeAutoRepository.get_by_id(pk)
        if not commande:
            return None
        
        # Déterminer le prochain statut
        prochain_statut = commande.prochain_statut
        if not prochain_statut:
            return commande
        
        # Mettre à jour le statut
        commande = CommandeAutoRepository.change_statut(pk, prochain_statut)
        
        # Si terminé, encaisser la transaction
        if prochain_statut == 'termine':
            transactions = TransactionRepository.get_all().filter(
                reference=commande.reference,
                statut='en_attente'
            )
            for transaction in transactions:
                TransactionRepository.encash(transaction.id)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action=f"Changement de statut commande auto",
                module="lavage_auto",
                reference=commande.reference,
                detail=f"Commande {commande.reference}: {commande.get_statut_display()}"
            )
        
        return commande
    
    @staticmethod
    def generer_recu(pk):
        """Génère les données pour un reçu"""
        commande = CommandeAutoRepository.get_by_id(pk)
        if not commande or commande.statut != 'termine':
            return None
        
        return {
            'reference': commande.reference,
            'date': commande.date_heure,
            'client': {
                'nom': commande.client.nom,
                'telephone': commande.client.telephone
            },
            'service': {
                'libelle': commande.prestation.nom,
                'duree': f"{commande.prestation.duree_min} min",
                'prix_unitaire': commande.prestation.prix
            },
            'vehicule': {
                'marque': commande.vehicule
            },
            'paiement': {
                'mode': commande.get_mode_paiement_display(),
                'montant': commande.montant
            },
            'notes': commande.notes
        }
    
    @staticmethod
    def get_commandes_by_statut(statut):
        """Récupère les commandes par statut"""
        return CommandeAutoRepository.get_by_statut(statut)
    
    @staticmethod
    def get_commandes_today():
        """Récupère les commandes du jour"""
        return CommandeAutoRepository.get_today()
    
    @staticmethod
    def search_commandes(query):
        """Recherche des commandes"""
        return CommandeAutoRepository.search(query)
    
    @staticmethod
    def get_stats():
        """Statistiques des commandes auto"""
        stats = CommandeAutoRepository.get_stats_by_period(7)
        
        return {
            'total': stats['total'],
            'en_attente': stats['waiting'],
            'en_cours': stats['in_progress'],
            'terminees': stats['completed'],
            'chiffre_affaires': stats['revenue'],
            'commandes_aujourdhui': CommandeAutoRepository.get_today().count(),
            'en_cours_aujourdhui': CommandeAutoRepository.get_today().filter(statut='en_cours').count()
        }
    
    @staticmethod
    def get_chiffre_affaires_period(start_date=None, end_date=None):
        """Calcule le chiffre d'affaires sur une période"""
        return CommandeAutoRepository.get_chiffre_affaires(start_date, end_date)
