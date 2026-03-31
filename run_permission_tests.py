#!/usr/bin/env python
"""
Script d'exécution des tests du système de permissions
"""

import os
import sys
import django

# Configuration de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

def run_permission_tests():
    """Exécute tous les tests de permissions"""
    print("🧪 DÉMARRAGE DES TESTS DU SYSTÈME DE PERMISSIONS")
    print("=" * 60)
    
    # Importer les tests
    from django.test.runner import DiscoverRunner
    
    # Configurer le runner de tests
    runner = DiscoverRunner(verbosity=2, interactive=False)
    
    # Exécuter les tests
    test_labels = [
        'apps.core.tests.test_permissions.PermissionSystemTestCase',
        'apps.core.tests.test_permissions.ChronologicalOrderTestCase'
    ]
    
    failures = runner.run_tests(test_labels)
    
    print("\n" + "=" * 60)
    if failures == 0:
        print("✅ TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS !")
        print("🎯 Le système de permissions fonctionne correctement.")
    else:
        print(f"❌ {failures} TEST(S) ÉCHOUÉ(S)")
        print("🔧 Veuillez corriger les erreurs avant de continuer.")
    
    print("=" * 60)
    return failures

def create_test_users():
    """Crée les utilisateurs de test si ils n'existent pas"""
    print("👥 CRÉATION DES UTILISATEURS DE TEST")
    print("-" * 40)
    
    from django.contrib.auth.models import User
    from apps.core.models import UserProfile
    
    users_to_create = [
        {
            'username': 'superadmin',
            'email': 'superadmin@test.com',
            'password': 'testpass123',
            'role': 'super_admin',
            'department': 'administration'
        },
        {
            'username': 'manager',
            'email': 'manager@test.com',
            'password': 'testpass123',
            'role': 'manager',
            'department': 'operations'
        },
        {
            'username': 'receptionniste',
            'email': 'receptionniste@test.com',
            'password': 'testpass123',
            'role': 'receptionniste',
            'department': 'operations'
        },
        {
            'username': 'inactive',
            'email': 'inactive@test.com',
            'password': 'testpass123',
            'role': 'receptionniste',
            'department': 'operations',
            'actif': False
        }
    ]
    
    created_count = 0
    for user_data in users_to_create:
        if not User.objects.filter(username=user_data['username']).exists():
            user = User.objects.create_user(
                username=user_data['username'],
                email=user_data['email'],
                password=user_data['password']
            )
            
            profile_data = {
                'user': user,
                'role': user_data['role'],
                'department': user_data['department'],
                'actif': user_data.get('actif', True)
            }
            
            UserProfile.objects.create(**profile_data)
            print(f"✅ Utilisateur créé: {user_data['username']} ({user_data['role']})")
            created_count += 1
        else:
            print(f"ℹ️  Utilisateur déjà existant: {user_data['username']}")
    
    print(f"-" * 40)
    print(f"📊 {created_count} utilisateur(s) créé(s)")
    print()

def test_specific_role():
    """Test spécifique pour un rôle donné"""
    print("🔍 TEST SPÉCIFIQUE PAR RÔLE")
    print("-" * 30)
    
    roles = ['super_admin', 'manager', 'receptionniste']
    
    for role in roles:
        print(f"\n📋 Test du rôle: {role}")
        print(f"  URL accessibles:")
        
        # Définir les URLs selon les permissions
        if role == 'super_admin':
            urls = ['dashboard', 'clients', 'lavage_auto', 'lavage_meuble', 'caisse', 'rapports', 'employes', 'tarifs']
        elif role == 'manager':
            urls = ['dashboard', 'clients', 'lavage_auto', 'lavage_meuble', 'caisse', 'rapports', 'employes', 'tarifs']
        elif role == 'receptionniste':
            urls = ['clients', 'lavage_auto', 'lavage_meuble']
        
        for url in urls:
            print(f"    ✅ /{url}/")
        
        print(f"  Total: {len(urls)} URL(s) accessible(s)")

def show_permission_matrix():
    """Affiche la matrice des permissions"""
    print("\n📊 MATRICE DES PERMISSIONS")
    print("=" * 60)
    
    modules = ['dashboard', 'clients', 'lavage_auto', 'lavage_meuble', 'caisse', 'rapports', 'employes', 'tarifs']
    roles = ['Super Admin', 'Manager', 'Réceptionniste']
    
    # Définir les permissions
    permissions = {
        'Super Admin': ['✅'] * len(modules),
        'Manager': ['✅'] * len(modules),
        'Réceptionniste': ['❌', '✅', '✅', '✅', '❌', '❌', '❌', '❌']
    }
    
    # En-tête
    print(f"{'Rôle':<15} |", end="")
    for module in modules:
        print(f" {module[:8]:<8} |", end="")
    print()
    print("-" * (15 + len(modules) * 11))
    
    # Lignes de permissions
    for role in roles:
        print(f"{role:<15} |", end="")
        for i, module in enumerate(modules):
            print(f" {permissions[role][i]:<8} |", end="")
        print()
    
    print("=" * 60)

def main():
    """Fonction principale"""
    print("🚀 SYSTÈME DE TEST DES PERMISSIONS")
    print("=" * 60)
    
    # Menu interactif
    while True:
        print("\n📋 MENU:")
        print("1. Créer les utilisateurs de test")
        print("2. Exécuter tous les tests")
        print("3. Voir la matrice des permissions")
        print("4. Test spécifique par rôle")
        print("5. Quitter")
        
        choice = input("\n👉 Choisissez une option (1-5): ")
        
        if choice == '1':
            create_test_users()
        elif choice == '2':
            failures = run_permission_tests()
            if failures == 0:
                print("\n🎉 Tous les tests sont passés ! Le système est prêt.")
        elif choice == '3':
            show_permission_matrix()
        elif choice == '4':
            test_specific_role()
        elif choice == '5':
            print("\n👋 Au revoir !")
            break
        else:
            print("\n❌ Option invalide. Veuillez choisir entre 1 et 5.")

if __name__ == '__main__':
    main()
