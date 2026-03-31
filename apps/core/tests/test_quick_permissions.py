"""
Test rapide du système de permissions
Exécutez ce fichier avec: python manage.py test apps.core.tests.test_permissions
"""

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from apps.core.models import UserProfile

class QuickPermissionTest(TestCase):
    """Test rapide des permissions principales"""
    
    def setUp(self):
        """Configuration rapide"""
        # Créer un réceptionniste
        self.receptionniste = User.objects.create_user(
            username='recep_test',
            password='test123'
        )
        UserProfile.objects.create(
            user=self.receptionniste,
            role='receptionniste',
            actif=True
        )
        
        # Créer un manager
        self.manager = User.objects.create_user(
            username='manager_test',
            password='test123'
        )
        UserProfile.objects.create(
            user=self.manager,
            role='manager',
            actif=True
        )
    
    def test_receptionniste_permissions(self):
        """Test des permissions du réceptionniste"""
        print("\n🧪 Test Réceptionniste...")
        
        # Modules accessibles (devraient fonctionner)
        accessible_modules = [
            'clients:list',
            'lavage_auto:list', 
            'lavage_meuble:dom_list'
        ]
        
        self.client.login(username='recep_test', password='test123')
        
        for module in accessible_modules:
            try:
                response = self.client.get(reverse(module))
                if response.status_code == 200:
                    print(f"  ✅ {module} - Accès autorisé")
                else:
                    print(f"  ❌ {module} - Statut: {response.status_code}")
            except Exception as e:
                print(f"  ❌ {module} - Erreur: {e}")
        
        # Modules non accessibles (devraient rediriger)
        restricted_modules = [
            'caisse:index',
            'rapports:index',
            'employes:list',
            'tarifs:list'
        ]
        
        for module in restricted_modules:
            try:
                response = self.client.get(reverse(module))
                if response.status_code == 302:
                    print(f"  ✅ {module} - Accès refusé (redirection)")
                else:
                    print(f"  ❌ {module} - Statut inattendu: {response.status_code}")
            except Exception as e:
                print(f"  ❌ {module} - Erreur: {e}")
        
        self.client.logout()
    
    def test_manager_permissions(self):
        """Test des permissions du manager"""
        print("\n🧪 Test Manager...")
        
        # Tous les modules devraient être accessibles
        all_modules = [
            'core:dashboard',
            'clients:list',
            'lavage_auto:list',
            'lavage_meuble:dom_list',
            'caisse:index',
            'rapports:index',
            'employes:list',
            'tarifs:list'
        ]
        
        self.client.login(username='manager_test', password='test123')
        
        for module in all_modules:
            try:
                response = self.client.get(reverse(module))
                if response.status_code == 200:
                    print(f"  ✅ {module} - Accès autorisé")
                else:
                    print(f"  ❌ {module} - Statut: {response.status_code}")
            except Exception as e:
                print(f"  ❌ {module} - Erreur: {e}")
        
        self.client.logout()
    
    def test_access_denied_page(self):
        """Test de la page d'accès refusé"""
        print("\n🧪 Test page access_denied...")
        
        self.client.login(username='recep_test', password='test123')
        
        try:
            response = self.client.get(reverse('core:access_denied'))
            if response.status_code == 200:
                print("  ✅ Page access_denied accessible")
            else:
                print(f"  ❌ Page access_denied - Statut: {response.status_code}")
        except Exception as e:
            print(f"  ❌ Page access_denied - Erreur: {e}")
        
        self.client.logout()

if __name__ == '__main__':
    print("🚀 Test rapide du système de permissions")
    print("Exécutez avec: python manage.py test apps.core.tests.test_permissions.QuickPermissionTest")
