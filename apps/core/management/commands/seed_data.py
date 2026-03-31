from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from datetime import date, timedelta
from decimal import Decimal
from apps.core.models import AgenceModel, UserProfile
from apps.clients.models import ClientModel
from apps.employes.models import EmployeModel, PointageModel, CongeModel
from apps.tarifs.models import PrestationAutoModel, TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel
from apps.lavage_auto.models import CommandeAutoModel
from apps.lavage_meuble.models import CommandeDomicileModel, CommandeMagasinModel, ArticleMeubleModel
from apps.caisse.models import TransactionModel, ClotureCaisseModel
from apps.rapports.models import ObjectifModel


class Command(BaseCommand):
    help = 'Peuple la base de données avec les données de test'

    def handle(self, *args, **options):
        self.stdout.write('Création des données de test...')
        
        # 1. Créer les utilisateurs
        self._create_users()
        
        # 2. Créer l'agence
        agence = self._create_agence()
        
        # 3. Créer les types de meubles et prestations
        types_meuble, prestations_meuble = self._create_tarifs_data()
        
        # 4. Créer les prestations auto
        prestations_auto = self._create_prestations_auto()
        
        # 5. Créer les tarifs meublé
        self._create_tarifs_meuble(types_meuble, prestations_meuble)
        
        # 6. Créer les clients
        clients = self._create_clients()
        
        # 7. Créer les employés
        employes = self._create_employes()
        
        # 8. Créer les pointages
        self._create_pointages(employes)
        
        # 9. Créer les commandes auto
        self._create_commandes_auto(clients, prestations_auto, agence)
        
        # 10. Créer les commandes domicile
        self._create_commandes_domicile(clients, agence, types_meuble, prestations_meuble)
        
        # 11. Créer les commandes magasin
        self._create_commandes_magasin(clients, agence, types_meuble, prestations_meuble)
        
        # 12. Créer les transactions
        self._create_transactions(clients)
        
        # 13. Créer les objectifs
        self._create_objectifs()
        
        self.stdout.write(self.style.SUCCESS('Données de test créées avec succès!'))

    def _create_users(self):
        """Crée les utilisateurs du système"""
        users_data = [
            ('admin', 'admin', 'super_admin'),
            ('manager', 'manager', 'manager'),
            ('reception', 'reception', 'receptionniste'),
            ('employe1', 'employe1', 'employe'),
            ('employe2', 'employe2', 'employe'),
        ]
        
        for username, password, role in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@cleanmanager.com',
                    'first_name': username.capitalize(),
                    'last_name': 'User',
                    'is_staff': role in ['super_admin', 'manager'],
                    'is_superuser': role == 'super_admin'
                }
            )
            
            if created:
                user.set_password(password)
                user.save()
            
            # Créer ou mettre à jour le profil utilisateur
            UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': role,
                    'agence': AgenceModel.objects.first()
                }
            )

    def _create_agence(self):
        """Crée l'agence principale"""
        agence, created = AgenceModel.objects.get_or_create(
            nom="CleanManager Agence Principale",
            defaults={
                'adresse': '123 Rue de la Propreté, Nouakchott',
                'telephone': '+222 45 123 456',
                'actif': True
            }
        )
        return agence

    def _create_tarifs_data(self):
        """Crée les types de meubles et prestations"""
        # Types de meubles
        types_data = [
            'Canapé', 'Fauteuil', 'Matelas', 'Tapis', 'Rideau',
            'Couette', 'Coussin', 'Voiture', 'Siège bébé', 'Linge de lit'
        ]
        
        types_meuble = []
        for nom in types_data:
            type_meuble, _ = TypeMeubleModel.objects.get_or_create(
                nom=nom,
                defaults={'actif': True}
            )
            types_meuble.append(type_meuble)
        
        # Prestations meublé
        prestations_data = [
            'Lavage simple', 'Lavage profond', 'Détachage', 'Imprégnation',
            'Séchage', 'Repassage', 'Nettoyage vapeur', 'Traitement anti-acarien'
        ]
        
        prestations_meuble = []
        for nom in prestations_data:
            prestation, _ = PrestationMeubleModel.objects.get_or_create(
                nom=nom,
                defaults={'actif': True}
            )
            prestations_meuble.append(prestation)
        
        return types_meuble, prestations_meuble

    def _create_prestations_auto(self):
        """Crée les prestations auto"""
        prestations_data = [
            ('Lavage extérieur simple', 500, 15),
            ('Lavage extérieur + intérieur', 1000, 30),
            ('Lavage complet avec cire', 1500, 45),
            ('Lavage luxe', 2500, 60),
            ('Nettoyage moteur', 800, 20),
            ('Shampoing sièges', 1200, 25),
            ('Polissage carrosserie', 2000, 40),
        ]
        
        prestations_auto = []
        for nom, prix, duree in prestations_data:
            prestation, _ = PrestationAutoModel.objects.get_or_create(
                nom=nom,
                defaults={
                    'prix': prix,
                    'duree_min': duree,
                    'actif': True
                }
            )
            prestations_auto.append(prestation)
        
        return prestations_auto

    def _create_tarifs_meuble(self, types_meuble, prestations_meuble):
        """Crée les tarifs meublé"""
        # Prix au m² par type et prestation
        prix_matrix = {
            ('Canapé', 'Lavage simple'): 150,
            ('Canapé', 'Lavage profond'): 250,
            ('Canapé', 'Détachage'): 300,
            ('Fauteuil', 'Lavage simple'): 100,
            ('Fauteuil', 'Lavage profond'): 180,
            ('Matelas', 'Lavage simple'): 80,
            ('Matelas', 'Lavage profond'): 150,
            ('Matelas', 'Traitement anti-acarien'): 200,
            ('Tapis', 'Lavage simple'): 120,
            ('Tapis', 'Lavage profond'): 200,
            ('Rideau', 'Lavage simple'): 60,
            ('Rideau', 'Repassage'): 80,
            ('Couette', 'Lavage simple'): 100,
            ('Couette', 'Séchage'): 50,
            ('Coussin', 'Lavage simple'): 40,
            ('Voiture', 'Lavage simple'): 200,
            ('Voiture', 'Lavage profond'): 350,
            ('Siège bébé', 'Lavage simple'): 80,
            ('Siège bébé', 'Détachage'): 120,
            ('Linge de lit', 'Lavage simple'): 70,
            ('Linge de lit', 'Repassage'): 90,
        }
        
        for type_meuble in types_meuble:
            for prestation in prestations_meuble:
                prix = prix_matrix.get((type_meuble.nom, prestation.nom), 100)
                
                TarifMeubleModel.objects.get_or_create(
                    type_meuble=type_meuble,
                    prestation=prestation,
                    defaults={'prix_m2': prix, 'actif': True}
                )

    def _create_clients(self):
        """Crée les clients de test"""
        clients_data = [
            ('Ahmed Ould Mohamed', '+222 45 123 001', 'Aoukar, Nouakchott'),
            ('Fatima Bint Ahmed', '+222 45 123 002', 'Tevragh Zeina, Nouakchott'),
            ('Mohamed Salem', '+222 45 123 003', 'Sébkha, Nouakchott'),
            ('Aichetou Mint Mohamed', '+222 45 123 004', 'Ksar, Nouakchott'),
            ('Baba Ould Baba', '+222 45 123 005', 'Teyarett, Nouakchott'),
            ('Mariam Mint Salem', '+222 45 123 006', 'El Mina, Nouakchott'),
            ('Sidi Ould Cheikh', '+222 45 123 007', 'Arafat, Nouakchott'),
            ('Khadija Mint Ahmed', '+222 45 123 008', 'Dar Naim, Nouakchott'),
            ('Moustapha Ould Moustapha', '+222 45 123 009', 'Riyadh, Nouakchott'),
            ('Zeinabou Mint Mohamed', '+222 45 123 010', 'Toujounine, Nouakchott'),
        ]
        
        clients = []
        for nom, telephone, adresse in clients_data:
            client, _ = ClientModel.objects.get_or_create(
                telephone=telephone,
                defaults={
                    'nom': nom,
                    'adresse': adresse,
                    'agence': AgenceModel.objects.first()
                }
            )
            clients.append(client)
        
        return clients

    def _create_employes(self):
        """Crée les employés de test"""
        employes_data = [
            ('Cheikh Ould Ahmed', 'auto', '+222 45 234 001', 25000, '2023-01-15'),
            ('Sidi Mohamed', 'auto', '+222 45 234 002', 25000, '2023-02-01'),
            ('Brahim Ould Mohamed', 'meuble', '+222 45 234 003', 22000, '2023-01-20'),
            ('Ali Ould Salem', 'meuble', '+222 45 234 004', 22000, '2023-03-01'),
            ('Moussa Ould Cheikh', 'polyvalent', '+222 45 234 005', 28000, '2022-11-15'),
            ('Oumar Mint Ahmed', 'polyvalent', '+222 45 234 006', 28000, '2023-04-01'),
        ]
        
        employes = []
        for nom, role, telephone, salaire, date_embauche in employes_data:
            employe, _ = EmployeModel.objects.get_or_create(
                nom_complet=nom,
                defaults={
                    'role': role,
                    'telephone': telephone,
                    'salaire': salaire,
                    'date_embauche': date.fromisoformat(date_embauche),
                    'actif': True
                }
            )
            employes.append(employe)
        
        return employes

    def _create_pointages(self, employes):
        """Crée les pointages du mois"""
        today = date.today()
        
        for i in range(30):  # 30 derniers jours
            jour = today - timedelta(days=i)
            if jour.weekday() < 5:  # Lundi-Vendredi
                for employe in employes:
                    if employe.actif:
                        # 90% de présence
                        import random
                        if random.random() < 0.9:
                            PointageModel.objects.get_or_create(
                                employe=employe,
                                date=jour,
                                defaults={
                                    'statut': 'present',
                                    'heure_arrivee': '08:00',
                                    'heure_depart': '17:00'
                                }
                            )

    def _create_commandes_auto(self, clients, prestations_auto, agence):
        """Crée les commandes auto de test"""
        vehicules = [
            ('Toyota Corolla', 'MRU-1234'),
            ('Renault Logan', 'MRU-5678'),
            ('Peugeot 308', 'MRU-9012'),
            ('Dacia Sandero', 'MRU-3456'),
            ('Hyundai Accent', 'MRU-7890'),
        ]
        
        for i in range(20):  # 20 commandes auto
            client = clients[i % len(clients)]
            prestation = prestations_auto[i % len(prestations_auto)]
            vehicule, plaque = vehicules[i % len(vehicules)]
            
            # Date aléatoire dans les 15 derniers jours
            jours_aleatoire = date.today() - timedelta(days=i % 15)
            
            commande, _ = CommandeAutoModel.objects.get_or_create(
                reference=f"AUTO-{jours_aleatoire.strftime('%Y%m%d')}-{i+1:03d}",
                defaults={
                    'client': client,
                    'prestation': prestation,
                    'vehicule': vehicule,
                    'plaque': plaque,
                    'date_heure': jours_aleatoire,
                    'mode_paiement': ['especes', 'bankily', 'masrivi'][i % 3],
                    'statut': ['attente', 'en_cours', 'termine'][i % 3],
                    'notes': f'Commande de test #{i+1}',
                    'agence': agence
                }
            )

    def _create_commandes_domicile(self, clients, agence, types_meuble, prestations_meuble):
        """Crée les commandes domicile de test"""
        for i in range(15):  # 15 commandes domicile
            client = clients[i % len(clients)]
            
            # Date aléatoire dans les 15 derniers jours
            jours_aleatoire = date.today() - timedelta(days=i % 15)
            
            commande, created = CommandeDomicileModel.objects.get_or_create(
                reference=f"DOM-{jours_aleatoire.strftime('%Y%m%d')}-{i+1:03d}",
                defaults={
                    'client': client,
                    'adresse': f'Adresse domicile {i+1}, Nouakchott',
                    'date_heure': jours_aleatoire,
                    'mode_paiement': ['especes', 'bankily', 'masrivi'][i % 3],
                    'statut': ['planifie', 'en_cours', 'termine'][i % 3],
                    'notes': f'Service domicile #{i+1}',
                    'agence': agence
                }
            )
            
            if created:
                # Créer 2-3 articles par commande
                for j in range(2 + (i % 2)):
                    type_meuble = types_meuble[j % len(types_meuble)]
                    prestation = prestations_meuble[(j + i) % len(prestations_meuble)]
                    
                    ArticleMeubleModel.objects.create(
                        commande_dom=commande,
                        type_meuble=type_meuble,
                        prestation=prestation,
                        longueur=Decimal('2.5') + Decimal(str(j * 0.5)),
                        largeur=Decimal('1.8') + Decimal(str(j * 0.3)),
                        prix_m2=Decimal('150')
                    )

    def _create_commandes_magasin(self, clients, agence, types_meuble, prestations_meuble):
        """Crée les commandes magasin de test"""
        for i in range(20):  # 20 commandes magasin
            client = clients[i % len(clients)]
            
            # Dates de dépôt et retrait
            date_depot = date.today() - timedelta(days=i % 20)
            date_prevue = date_depot + timedelta(days=3)
            
            commande, created = CommandeMagasinModel.objects.get_or_create(
                reference=f"MAG-{date_depot.strftime('%Y%m%d')}-{i+1:03d}",
                defaults={
                    'client': client,
                    'date_depot': date_depot,
                    'date_prevue': date_prevue,
                    'mode_paiement': ['especes', 'bankily', 'masrivi'][i % 3],
                    'avance': Decimal('1000') if i % 3 == 0 else Decimal('0'),
                    'statut': ['depose', 'nettoyage', 'pret', 'recupere'][i % 4],
                    'notes': f'Dépôt magasin #{i+1}',
                    'agence': agence
                }
            )
            
            if created:
                # Créer 1-2 articles par commande
                for j in range(1 + (i % 2)):
                    type_meuble = types_meuble[j % len(types_meuble)]
                    prestation = prestations_meuble[(j + i) % len(prestations_meuble)]
                    
                    ArticleMeubleModel.objects.create(
                        commande_mag=commande,
                        type_meuble=type_meuble,
                        prestation=prestation,
                        longueur=Decimal('2.0') + Decimal(str(j * 0.8)),
                        largeur=Decimal('1.5') + Decimal(str(j * 0.4)),
                        prix_m2=Decimal('180')
                    )

    def _create_transactions(self, clients):
        """Crée les transactions de test"""
        # Transactions des commandes terminées
        for commande in CommandeAutoModel.objects.filter(statut='termine'):
            TransactionModel.objects.get_or_create(
                reference=commande.reference,
                defaults={
                    'type_transaction': 'complet',
                    'client': commande.client,
                    'libelle_service': f"Lavage auto - {commande.prestation.nom}",
                    'montant': commande.montant,
                    'mode_paiement': commande.mode_paiement,
                    'statut': 'encaisse',
                    'date_heure': commande.date_heure
                }
            )
        
        # Transactions manuelles
        for i in range(10):
            client = clients[i % len(clients)]
            TransactionModel.objects.get_or_create(
                reference=f"MAN-{date.today().strftime('%Y%m%d')}-{i+1:03d}",
                defaults={
                    'type_transaction': 'complet',
                    'client': client,
                    'libelle_service': f'Service manuel #{i+1}',
                    'montant': Decimal(str(500 + (i * 100))),
                    'mode_paiement': ['especes', 'bankily', 'masrivi', 'credit'][i % 4],
                    'statut': 'encaisse',
                    'date_heure': date.today() - timedelta(hours=i)
                }
            )

    def _create_objectifs(self):
        """Crée les objectifs mensuels"""
        today = date.today()
        
        # Objectifs pour les 6 derniers mois
        for i in range(6):
            mois = ((today.month - i - 1) % 12) + 1
            annee = today.year if today.month > i else today.year - 1
            
            ObjectifModel.objects.get_or_create(
                mois=mois,
                annee=annee,
                defaults={
                    'objectif_auto': 500000,
                    'objectif_domicile': 300000,
                    'objectif_magasin': 400000
                }
            )
