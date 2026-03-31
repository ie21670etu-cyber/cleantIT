from datetime import date
from .repositories import TransactionRepository, ClotureCaisseRepository
from apps.core.services import JournalActionService


class TransactionService:
    """Service pour la gestion des transactions"""
    
    @staticmethod
    def create_transaction(data, utilisateur=None):
        """Crée une nouvelle transaction"""
        transaction = TransactionRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création de transaction",
                module="caisse",
                reference=transaction.reference,
                detail=f"Transaction {transaction.reference}: {transaction.montant} MRU"
            )
        
        return transaction
    
    @staticmethod
    def encash_transaction(pk, utilisateur=None):
        """Encaisse une transaction"""
        transaction = TransactionRepository.encash(pk)
        
        # Journaliser l'action
        if utilisateur and transaction:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Encaissement de transaction",
                module="caisse",
                reference=transaction.reference,
                detail=f"Encaissement de {transaction.montant} MRU"
            )
        
        return transaction
    
    @staticmethod
    def cancel_transaction(pk, utilisateur=None):
        """Annule une transaction"""
        transaction = TransactionRepository.cancel(pk)
        
        # Journaliser l'action
        if utilisateur and transaction:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Annulation de transaction",
                module="caisse",
                reference=transaction.reference,
                detail=f"Annulation de {transaction.montant} MRU"
            )
        
        return transaction
    
    @staticmethod
    def get_transactions_today():
        """Récupère les transactions du jour"""
        return TransactionRepository.get_today()
    
    @staticmethod
    def get_encashed_transactions():
        """Récupère les transactions encaissées"""
        return TransactionRepository.get_encashed()
    
    @staticmethod
    def get_pending_transactions():
        """Récupère les transactions en attente"""
        return TransactionRepository.get_pending()
    
    @staticmethod
    def get_transactions_by_mode(mode_paiement):
        """Récupère les transactions par mode de paiement"""
        return TransactionRepository.get_by_mode_paiement(mode_paiement)
    
    @staticmethod
    def search_transactions(query):
        """Recherche des transactions"""
        return TransactionRepository.search(query)
    
    @staticmethod
    def get_daily_totals(date_target=None):
        """Calcule les totaux quotidiens par mode de paiement"""
        return TransactionRepository.get_daily_totals(date_target)
    
    @staticmethod
    def get_monthly_totals(year, month):
        """Calcule les totaux mensuels"""
        return TransactionRepository.get_monthly_totals(year, month)
    
    @staticmethod
    def get_stats():
        """Statistiques des transactions"""
        today = date.today()
        
        # Transactions du jour
        today_transactions = TransactionRepository.get_today()
        today_encashed = today_transactions.filter(statut='encaisse')
        today_pending = today_transactions.filter(statut='en_attente')
        
        # Totaux du jour
        daily_totals = TransactionService.get_daily_totals()
        
        # Transactions en attente globales
        pending_transactions = TransactionRepository.get_pending()
        
        return {
            'transactions_aujourdhui': today_transactions.count(),
            'encaissees_aujourdhui': today_encashed.count(),
            'en_attente_aujourdhui': today_pending.count(),
            'total_especes': daily_totals['especes'],
            'total_bankily': daily_totals['bankily'],
            'total_masrivi': daily_totals['masrivi'],
            'total_credit': daily_totals['credit'],
            'total_general': sum(daily_totals.values()),
            'transactions_en_attente_globales': pending_transactions.count(),
            'montant_en_attente': sum(t.montant for t in pending_transactions)
        }


class ClotureCaisseService:
    """Service pour la gestion des clôtures de caisse"""
    
    @staticmethod
    def cloturer_caisse(date_target, utilisateur):
        """Clôture la caisse pour une date"""
        # Vérifier si déjà clôturé
        if ClotureCaisseRepository.is_closed(date_target):
            existing = ClotureCaisseRepository.get_by_date(date_target)
            return existing, False
        
        # Créer la clôture
        cloture = ClotureCaisseRepository.create_daily_closure(date_target, utilisateur)
        
        # Journaliser l'action
        JournalActionService.log_action(
            utilisateur=utilisateur,
            action="Clôture de caisse",
            module="caisse",
            reference=str(cloture.date),
            detail=f"Clôture du {cloture.date}: {cloture.total_general} MRU"
        )
        
        return cloture, True
    
    @staticmethod
    def get_cloture_by_date(date_target):
        """Récupère une clôture par date"""
        return ClotureCaisseRepository.get_by_date(date_target)
    
    @staticmethod
    def get_monthly_closures(year, month):
        """Récupère les clôtures d'un mois"""
        return ClotureCaisseRepository.get_monthly_closures(year, month)
    
    @staticmethod
    def is_closed(date_target):
        """Vérifie si une journée est clôturée"""
        return ClotureCaisseRepository.is_closed(date_target)
    
    @staticmethod
    def get_monthly_stats(year, month):
        """Statistiques mensuelles des clôtures"""
        closures = ClotureCaisseService.get_monthly_closures(year, month)
        
        if not closures:
            return {
                'total_jours': 0,
                'jours_clotures': 0,
                'total_especes': 0,
                'total_bankily': 0,
                'total_masrivi': 0,
                'total_credit': 0,
                'total_general': 0,
                'moyenne_journaliere': 0
            }
        
        total_especes = sum(c.total_especes for c in closures)
        total_bankily = sum(c.total_bankily for c in closures)
        total_masrivi = sum(c.total_masrivi for c in closures)
        total_credit = sum(c.total_credit for c in closures)
        total_general = sum(c.total_general for c in closures)
        
        return {
            'total_jours': len(closures),
            'jours_clotures': len(closures),
            'total_especes': total_especes,
            'total_bankily': total_bankily,
            'total_masrivi': total_masrivi,
            'total_credit': total_credit,
            'total_general': total_general,
            'moyenne_journaliere': total_general / len(closures) if closures else 0
        }
