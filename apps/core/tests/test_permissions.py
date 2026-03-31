from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from apps.core.models import UserProfile
from datetime import date

class PermissionSystemTestCase(TestCase):
    """Tests complets du système de permissions"""
    
    def setUp(self):
        """Configuration des utilisateurs de test"""
        self.client = Client()
        
        # Créer les utilisateurs avec différents rôles
        self.super_admin = User.objects.create_user(
            username='superadmin',
            email='superadmin@test.com',
            password='testpass123'
        )
        UserProfile.objects.create(
            user=self.super_admin,
            role='super_admin',
            department='administration',
            actif=True
        )
        
        self.manager = User.objects.create_user(
            username='manager',
            email='manager@test.com',
            password='testpass123'
        )
        UserProfile.objects.create(
            user=self.manager,
            role='manager',
            department='operations',
            actif=True
        )
        
        self.receptionniste = User.objects.create_user(
            username='receptionniste',
            email='receptionniste@test.com',
            password='testpass123'
        )
        UserProfile.objects.create(
            user=self.receptionniste,
            role='receptionniste',
            department='operations',
            actif=True
        )
        
        self.inactive_user = User.objects.create_user(
            username='inactive',
            email='inactive@test.com',
            password='testpass123'
        )
        UserProfile.objects.create(
            user=self.inactive_user,
            role='receptionniste',
            department='operations',
            actif=False
        )

    def test_dashboard_permissions(self):
        """Test des permissions du dashboard"""
        # URLs à tester
        dashboard_url = reverse('core:dashboard')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste ne doit PAS avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(dashboard_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(dashboard_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_clients_permissions(self):
        """Test des permissions du module clients"""
        # URLs à tester
        clients_list_url = reverse('clients:list')
        clients_create_url = reverse('clients:create')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(clients_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(clients_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(clients_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(clients_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste doit avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(clients_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(clients_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(clients_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_lavage_auto_permissions(self):
        """Test des permissions du module lavage auto"""
        # URLs à tester
        lavage_auto_list_url = reverse('lavage_auto:list')
        lavage_auto_create_url = reverse('lavage_auto:create')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(lavage_auto_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(lavage_auto_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(lavage_auto_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(lavage_auto_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste doit avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(lavage_auto_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(lavage_auto_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(lavage_auto_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_lavage_meuble_permissions(self):
        """Test des permissions du module lavage meuble"""
        # URLs à tester
        lavage_meuble_dom_list_url = reverse('lavage_meuble:dom_list')
        lavage_meuble_dom_create_url = reverse('lavage_meuble:dom_create')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(lavage_meuble_dom_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(lavage_meuble_dom_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(lavage_meuble_dom_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(lavage_meuble_dom_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste doit avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(lavage_meuble_dom_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(lavage_meuble_dom_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(lavage_meuble_dom_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_caisse_permissions(self):
        """Test des permissions du module caisse"""
        # URLs à tester
        caisse_index_url = reverse('caisse:index')
        caisse_create_url = reverse('caisse:create')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(caisse_index_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(caisse_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(caisse_index_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(caisse_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste ne doit PAS avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(caisse_index_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        response = self.client.get(caisse_create_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(caisse_index_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_rapports_permissions(self):
        """Test des permissions du module rapports"""
        # URLs à tester
        rapports_index_url = reverse('rapports:index')
        rapports_ventes_url = reverse('rapports:ventes')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(rapports_index_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(rapports_ventes_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(rapports_index_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(rapports_ventes_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste ne doit PAS avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(rapports_index_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        response = self.client.get(rapports_ventes_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(rapports_index_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_employes_permissions(self):
        """Test des permissions du module employés"""
        # URLs à tester
        employes_list_url = reverse('employes:list')
        employes_create_url = reverse('employes:create')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(employes_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(employes_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(employes_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(employes_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste ne doit PAS avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(employes_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        response = self.client.get(employes_create_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(employes_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_tarifs_permissions(self):
        """Test des permissions du module tarifs"""
        # URLs à tester
        tarifs_list_url = reverse('tarifs:list')
        tarifs_auto_create_url = reverse('tarifs:auto_create')
        
        # Super Admin doit avoir accès
        self.client.login(username='superadmin', password='testpass123')
        response = self.client.get(tarifs_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(tarifs_auto_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Manager doit avoir accès
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(tarifs_list_url)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(tarifs_auto_create_url)
        self.assertEqual(response.status_code, 200)
        self.client.logout()
        
        # Réceptionniste ne doit PAS avoir accès
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(tarifs_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        response = self.client.get(tarifs_auto_create_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()
        
        # Utilisateur inactif ne doit PAS avoir accès
        self.client.login(username='inactive', password='testpass123')
        response = self.client.get(tarifs_list_url)
        self.assertEqual(response.status_code, 302)  # Redirection vers access_denied
        self.client.logout()

    def test_access_denied_page(self):
        """Test de la page d'accès refusé"""
        access_denied_url = reverse('core:access_denied')
        
        # La page access_denied doit être accessible à tout utilisateur connecté
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(access_denied_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Accès Refusé")
        self.client.logout()

    def test_unauthenticated_access(self):
        """Test de l'accès non authentifié"""
        urls_to_test = [
            reverse('core:dashboard'),
            reverse('clients:list'),
            reverse('lavage_auto:list'),
            reverse('lavage_meuble:dom_list'),
            reverse('caisse:index'),
            reverse('rapports:index'),
            reverse('employes:list'),
            reverse('tarifs:list'),
        ]
        
        for url in urls_to_test:
            response = self.client.get(url)
            # Les URLs non authentifiées doivent rediriger vers login
            self.assertEqual(response.status_code, 302)

    def test_permission_flow(self):
        """Test du flux de permissions complet"""
        # Test 1: Réceptionniste essaie d'accéder à la caisse
        self.client.login(username='receptionniste', password='testpass123')
        response = self.client.get(reverse('caisse:index'))
        self.assertEqual(response.status_code, 302)
        
        # Vérifier que la redirection va vers access_denied
        self.assertRedirects(response, reverse('core:access_denied'))
        self.client.logout()
        
        # Test 2: Manager essaie d'accéder à la caisse (doit fonctionner)
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(reverse('caisse:index'))
        self.assertEqual(response.status_code, 200)
        self.client.logout()

class ChronologicalOrderTestCase(TestCase):
    """Test de l'ordre chronologique des commandes"""
    
    def setUp(self):
        """Configuration pour les tests chronologiques"""
        self.client = Client()
        
        # Créer un utilisateur manager
        self.manager = User.objects.create_user(
            username='manager',
            email='manager@test.com',
            password='testpass123'
        )
        UserProfile.objects.create(
            user=self.manager,
            role='manager',
            department='operations',
            actif=True
        )

    def test_lavage_auto_chronological_order(self):
        """Test de l'ordre chronologique dans lavage_auto"""
        from apps.lavage_auto.models import CommandeAutoModel
        from apps.clients.models import ClientModel
        from apps.tarifs.models import PrestationAutoModel
        
        # Créer un client
        client = ClientModel.objects.create(
            nom='Test Client',
            telephone='123456789'
        )
        
        # Créer une prestation
        prestation = PrestationAutoModel.objects.create(
            nom='Lavage Standard',
            prix=50.0,
            duree_min=30
        )
        
        # Créer des commandes avec des dates différentes
        from datetime import datetime, timedelta
        
        # Commande 1: Plus ancienne
        commande1 = CommandeAutoModel.objects.create(
            reference='CMD-001',
            client=client,
            prestation=prestation,
            date_heure=datetime.now() - timedelta(hours=2),
            montant=50.0,
            statut='en_cours'
        )
        
        # Commande 2: Plus récente
        commande2 = CommandeAutoModel.objects.create(
            reference='CMD-002',
            client=client,
            prestation=prestation,
            date_heure=datetime.now() - timedelta(hours=1),
            montant=50.0,
            statut='en_cours'
        )
        
        # Commande 3: La plus récente
        commande3 = CommandeAutoModel.objects.create(
            reference='CMD-003',
            client=client,
            prestation=prestation,
            date_heure=datetime.now(),
            montant=50.0,
            statut='en_cours'
        )
        
        # Se connecter et tester l'ordre
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(reverse('lavage_auto:list'))
        self.assertEqual(response.status_code, 200)
        
        # Vérifier que les commandes sont dans l'ordre chronologique (plus ancienne en premier)
        commandes = response.context['commandes']
        self.assertEqual(len(commandes), 3)
        self.assertEqual(commandes[0].reference, 'CMD-001')  # Plus ancienne
        self.assertEqual(commandes[1].reference, 'CMD-002')
        self.assertEqual(commandes[2].reference, 'CMD-003')  # Plus récente
