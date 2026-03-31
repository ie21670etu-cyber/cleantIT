#!/usr/bin/env python
"""
Script simple pour tester rapidement les permissions
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

def quick_test():
    """Test rapide des permissions"""
    print("🧪 TEST RAPIDE DES PERMISSIONS")
    print("=" * 50)
    
    # Importer les tests
    from django.test.runner import DiscoverRunner
    
    # Exécuter seulement le test rapide
    runner = DiscoverRunner(verbosity=2, interactive=False)
    failures = runner.run_tests(['apps.core.tests.test_quick_permissions.QuickPermissionTest'])
    
    print("\n" + "=" * 50)
    if failures == 0:
        print("✅ TEST RAPIDE RÉUSSI !")
        print("🎯 Les permissions de base fonctionnent.")
    else:
        print(f"❌ {failures} test(s) échoué(s)")
        print("🔧 Vérifiez la configuration des permissions.")
    
    print("=" * 50)

def create_test_users():
    """Crée rapidement les utilisateurs de test"""
    print("👥 CRÉATION DES UTILISATEURS DE TEST")
    print("-" * 40)
    
    from django.contrib.auth.models import User
    from apps.core.models import UserProfile
    
    # Réceptionniste
    if not User.objects.filter(username='receptionniste').exists():
        user = User.objects.create_user('receptionniste', password='test123')
        UserProfile.objects.create(user=user, role='receptionniste', actif=True)
        print("✅ Réceptionniste créé (login: receptionniste, pass: test123)")
    else:
        print("ℹ️  Réceptionniste déjà existant")
    
    # Manager
    if not User.objects.filter(username='manager').exists():
        user = User.objects.create_user('manager', password='test123')
        UserProfile.objects.create(user=user, role='manager', actif=True)
        print("✅ Manager créé (login: manager, pass: test123)")
    else:
        print("ℹ️  Manager déjà existant")
    
    # Super Admin
    if not User.objects.filter(username='superadmin').exists():
        user = User.objects.create_user('superadmin', password='test123')
        UserProfile.objects.create(user=user, role='super_admin', actif=True)
        print("✅ Super Admin créé (login: superadmin, pass: test123)")
    else:
        print("ℹ️  Super Admin déjà existant")
    
    print("-" * 40)
    print("📊 Utilisateurs prêts pour les tests !")

def show_urls():
    """Affiche les URLs principales à tester"""
    print("\n🌐 URLS À TESTER MANUELLEMENT")
    print("=" * 50)
    
    urls = {
        "Réceptionniste (accès autorisé)": [
            "http://127.0.0.1:8000/clients/",
            "http://127.0.0.1:8000/lavage_auto/",
            "http://127.0.0.1:8000/lavage_meuble/"
        ],
        "Réceptionniste (accès refusé)": [
            "http://127.0.0.1:8000/caisse/",
            "http://127.0.0.1:8000/rapports/",
            "http://127.0.0.1:8000/employes/",
            "http://127.0.0.1:8000/tarifs/"
        ],
        "Manager (accès autorisé)": [
            "http://127.0.0.1:8000/dashboard/",
            "http://127.0.0.1:8000/caisse/",
            "http://127.0.0.1:8000/rapports/",
            "http://127.0.0.1:8000/employes/",
            "http://127.0.0.1:8000/tarifs/"
        ]
    }
    
    for category, url_list in urls.items():
        print(f"\n📋 {category}:")
        for url in url_list:
            print(f"  🔗 {url}")
    
    print("\n" + "=" * 50)
    print("🔑 Identifiants de test:")
    print("  Réceptionniste: receptionniste / test123")
    print("  Manager: manager / test123")
    print("  Super Admin: superadmin / test123")

def main():
    """Menu principal"""
    print("🚀 UTILITAIRE DE TEST DES PERMISSIONS")
    print("=" * 50)
    
    while True:
        print("\n📋 MENU:")
        print("1. Créer les utilisateurs de test")
        print("2. Exécuter le test rapide")
        print("3. Voir les URLs à tester")
        print("4. Quitter")
        
        choice = input("\n👉 Choix (1-4): ")
        
        if choice == '1':
            create_test_users()
        elif choice == '2':
            quick_test()
        elif choice == '3':
            show_urls()
        elif choice == '4':
            print("\n👋 Au revoir !")
            break
        else:
            print("\n❌ Choix invalide.")

if __name__ == '__main__':
    main()
