from datetime import date
from .repositories import (
    CommandeDomicileRepository, CommandeMagasinRepository, 
    ArticleMeubleRepository
)
from apps.clients.services import ClientService
from apps.tarifs.services import TarifMeubleService
from apps.caisse.repositories import TransactionRepository
from apps.core.services import JournalActionService


class CommandeDomicileService:
    """Service pour la gestion des commandes domicile"""
    
    @staticmethod
    def creer_commande(data, articles_data, utilisateur=None):
        """Crée une nouvelle commande domicile"""
        # Récupérer ou créer le client
        client, created = ClientService.get_or_create_client(
            data['telephone'],
            defaults={'nom': data.get('nom', '')}
        )
        
        # Créer la commande
        commande_data = {
            'client': client,
            'adresse': data['adresse'],
            'date_heure': data.get('date_heure', date.today()),
            'mode_paiement': data.get('mode_paiement', 'especes'),
            'notes': data.get('notes', ''),
        }
        
        commande = CommandeDomicileRepository.create(commande_data)
        
        # Créer les articles
        for article_data in articles_data:
            article_data['commande_dom'] = commande
            ArticleMeubleRepository.create(article_data)
        
        # Créer la transaction
        TransactionRepository.create({
            'reference': commande.reference,
            'type_transaction': 'complet',
            'client': client,
            'libelle_service': f"Service domicile - {commande.adresse}",
            'montant': commande.montant_total,
            'mode_paiement': commande.mode_paiement,
            'statut': 'en_attente' if commande.statut != 'termine' else 'encaisse'
        })
        
        # Journaliser l'action
        if utilisateur:
            action = "Création de commande domicile"
            if created:
                action += " avec nouveau client"
            
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action=action,
                module="lavage_meuble",
                reference=commande.reference,
                detail=f"Commande {commande.reference} pour {client.nom} - {commande.adresse}"
            )
        
        return commande
    
    @staticmethod
    def changer_statut(pk, utilisateur=None):
        """Change le statut d'une commande domicile"""
        commande = CommandeDomicileRepository.get_by_id(pk)
        if not commande:
            return None
        
        # Déterminer le prochain statut
        prochain_statut = commande.prochain_statut
        if not prochain_statut:
            return commande
        
        # Mettre à jour le statut
        commande = CommandeDomicileRepository.change_statut(pk, prochain_statut)
        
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
                action=f"Changement de statut commande domicile",
                module="lavage_meuble",
                reference=commande.reference,
                detail=f"Commande {commande.reference}: {commande.get_statut_display()}"
            )
        
        return commande
    
    @staticmethod
    def generer_recu(pk):
        """Génère les données pour un reçu"""
        commande = CommandeDomicileRepository.get_by_id(pk)
        if not commande or commande.statut != 'termine':
            return None
        
        articles = ArticleMeubleRepository.get_by_commande_domicile(commande.id)
        
        return {
            'reference': commande.reference,
            'date': commande.date_heure,
            'client': {
                'nom': commande.client.nom,
                'telephone': commande.client.telephone
            },
            'adresse': commande.adresse,
            'articles': [
                {
                    'type_meuble': article.type_meuble.nom,
                    'prestation': article.prestation.nom,
                    'longueur': article.longueur,
                    'largeur': article.largeur,
                    'surface': article.surface,
                    'prix_m2': article.prix_m2,
                    'sous_total': article.sous_total
                }
                for article in articles
            ],
            'paiement': {
                'mode': commande.get_mode_paiement_display(),
                'montant_total': commande.montant_total
            },
            'notes': commande.notes
        }
    
    @staticmethod
    def get_commandes_today():
        """Récupère les commandes domicile du jour"""
        return CommandeDomicileRepository.get_today()


class CommandeMagasinService:
    """Service pour la gestion des commandes magasin"""
    
    @staticmethod
    def creer_commande(data, articles_data, utilisateur=None):
        """Crée une nouvelle commande magasin"""
        print(f"SERVICE - Articles data reçus: {articles_data}")
        print(f"SERVICE - Form data: {data}")
        
        try:
            # Récupérer ou créer le client
            client, created = ClientService.get_or_create_client(
                data['telephone'],
                defaults={'nom': data.get('nom', '')}
            )
            print(f"SERVICE - Client: {client}, created: {created}")
            
            # Créer la commande
            commande_data = {
                'client': client,
                'date_depot': data['date_depot'],
                'date_prevue': data['date_prevue'],
                'mode_paiement': data.get('mode_paiement', 'especes'),
                'notes': data.get('notes', ''),
                'avance': data.get('avance', 0)
            }
            
            print(f"SERVICE - Commande data: {commande_data}")
            commande = CommandeMagasinRepository.create(commande_data)
            print(f"SERVICE - Commande créée: {commande}")
            
            # Créer les articles
            total_articles = 0
            for i, article_data in enumerate(articles_data):
                print(f"SERVICE - Traitement article {i}: {article_data}")
                
                # Validation des données avant traitement
                if not isinstance(article_data.get('longueur'), (int, float)):
                    raise ValueError(f"Longueur invalide: {article_data.get('longueur')} (type: {type(article_data.get('longueur'))})")
                if not isinstance(article_data.get('largeur'), (int, float)):
                    raise ValueError(f"Largeur invalide: {article_data.get('largeur')} (type: {type(article_data.get('largeur'))})")
                
                article_data['prix_m2'] = TarifMeubleService.get_prix_m2(
                    article_data['type_meuble_id'],
                    article_data['prestation_id']
                )
                print(f"SERVICE - Prix m2: {article_data['prix_m2']}")
                
                # Créer l'article correctement
                article_data['commande_mag'] = commande
                article = ArticleMeubleRepository.create(article_data)
                total_articles += article.sous_total
                print(f"SERVICE - Article créé: {article}, sous_total: {article.sous_total}")
            
            # Mettre à jour le montant total
            commande.montant_total = total_articles
            commande.save()
            print(f"SERVICE - Commande finale: {commande}")
            
            # Créer les transactions
            if commande.avance > 0:
                # Transaction pour l'avance
                TransactionRepository.create({
                    'reference': commande.reference,
                    'type_transaction': 'avance',
                    'client': client,
                    'libelle_service': f"Avance dépôt - {commande.reference}",
                    'montant': commande.avance,
                    'mode_paiement': commande.mode_paiement,
                    'statut': 'encaisse'
                })
            
            # Transaction pour le reste (en attente)
            reste = commande.reste_a_payer
            if reste > 0:
                TransactionRepository.create({
                    'reference': commande.reference,
                    'type_transaction': 'solde',
                    'client': client,
                    'libelle_service': f"Solde dépôt - {commande.reference}",
                    'montant': reste,
                    'mode_paiement': commande.mode_paiement,
                    'statut': 'en_attente'
                })
            
            # Journaliser l'action
            if utilisateur:
                JournalActionService.log_action(
                    utilisateur=utilisateur,
                    action="Création dépôt magasin",
                    module="lavage_meuble",
                    reference=commande.reference,
                    detail=f"Création du dépôt magasin {commande.reference} pour {client.nom}"
                )
            
            return commande
            
        except Exception as e:
            print(f"SERVICE - Erreur: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
        
    @staticmethod
    def changer_statut(pk, utilisateur=None):
        """Change le statut d'une commande magasin"""
        commande = CommandeMagasinRepository.get_by_id(pk)
        if not commande:
            return None
        
        # Déterminer le prochain statut
        prochain_statut = commande.prochain_statut
        if not prochain_statut:
            return commande
        
        # Mettre à jour le statut
        commande = CommandeMagasinRepository.change_statut(pk, prochain_statut)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action=f"Changement de statut commande magasin",
                module="lavage_meuble",
                reference=commande.reference,
                detail=f"Commande {commande.reference}: {commande.get_statut_display()}"
            )
        
        return commande
    
    @staticmethod
    def encaisser_solde(pk, mode_paiement, utilisateur=None):
        """Encaisse le solde d'une commande magasin"""
        commande = CommandeMagasinRepository.get_by_id(pk)
        if not commande or commande.statut != 'pret':
            return None
        
        # Encaisser la transaction du solde
        transactions = TransactionRepository.get_all().filter(
            reference=commande.reference,
            type_transaction='solde',
            statut='en_attente'
        )
        
        for transaction in transactions:
            transaction.mode_paiement = mode_paiement
            TransactionRepository.update(transaction.id, {
                'mode_paiement': mode_paiement
            })
            TransactionRepository.encash(transaction.id)
        
        # Changer le statut à récupéré
        commande = CommandeMagasinRepository.change_statut(pk, 'recupere')
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Encaissement solde commande magasin",
                module="lavage_meuble",
                reference=commande.reference,
                detail=f"Encaissement du solde de {commande.reste_a_payer} MRU"
            )
        
        return commande
    
    @staticmethod
    def generer_ticket(pk):
        """Génère les données pour un ticket de dépôt"""
        commande = CommandeMagasinRepository.get_by_id(pk)
        if not commande:
            return None
        
        articles = ArticleMeubleRepository.get_by_commande_magasin(commande.id)
        
        return {
            'reference': commande.reference,
            'date_depot': commande.date_depot,
            'date_prevue': commande.date_prevue,
            'client': {
                'nom': commande.client.nom,
                'telephone': commande.client.telephone
            },
            'articles': [
                {
                    'type_meuble': article.type_meuble.nom,
                    'prestation': article.prestation.nom,
                    'description': f"{article.type_meuble.nom} - {article.prestation.nom}"
                }
                for article in articles
            ],
            'paiement': {
                'montant_total': commande.montant_total,
                'avance': commande.avance,
                'reste': commande.reste_a_payer,
                'mode_paiement': commande.get_mode_paiement_display()
            },
            'statut': commande.get_statut_display(),
            'notes': commande.notes
        }
    
    @staticmethod
    def generer_recu(pk):
        """Génère les données pour un reçu final"""
        commande = CommandeMagasinRepository.get_by_id(pk)
        if not commande or commande.statut != 'recupere':
            return None
        
        articles = ArticleMeubleRepository.get_by_commande_magasin(commande.id)
        
        return {
            'reference': commande.reference,
            'date_recupere': commande.created_at,
            'client': {
                'nom': commande.client.nom,
                'telephone': commande.client.telephone
            },
            'articles': [
                {
                    'type_meuble': article.type_meuble.nom,
                    'prestation': article.prestation.nom,
                    'longueur': article.longueur,
                    'largeur': article.largeur,
                    'surface': article.surface,
                    'prix_m2': article.prix_m2,
                    'sous_total': article.sous_total
                }
                for article in articles
            ],
            'paiement': {
                'montant_total': commande.montant_total,
                'avance': commande.avance,
                'solde': commande.reste_a_payer,
                'mode_paiement': commande.get_mode_paiement_display()
            },
            'notes': commande.notes
        }
    
    @staticmethod
    def get_commandes_today():
        """Récupère les commandes magasin du jour"""
        return CommandeMagasinRepository.get_today()
    
    @staticmethod
    def get_commandes_ready_today():
        """Récupère les commandes prêtes pour aujourd'hui"""
        return CommandeMagasinRepository.get_ready_today()
    
    @staticmethod
    def get_alertes_retrait():
        """Récupère les alertes de retrait (commandes prêtes non récupérées)"""
        return CommandeMagasinRepository.get_ready()
    
    @staticmethod
    def get_all_commandes():
        """Récupère toutes les commandes magasin"""
        return CommandeMagasinRepository.get_all()
    
    @staticmethod
    def get_commande_by_id(commande_id):
        """Récupère une commande magasin par ID"""
        return CommandeMagasinRepository.get_by_id(commande_id)
