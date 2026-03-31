#!/usr/bin/env python
"""
Script pour créer des données de test (prestations, types de meubles, etc.)
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

def create_prestations_auto():
    """Crée des prestations auto de test"""
    print("🚗 Création des prestations auto...")
    
    from apps.tarifs.models import PrestationAutoModel
    from apps.tarifs.services import PrestationAutoService
    
    prestations_data = [
        {'nom': 'Lavage Standard', 'prix': 500.0, 'duree_min': 30},
        {'nom': 'Lavage Premium', 'prix': 800.0, 'duree_min': 45},
        {'nom': 'Lavage Complet', 'prix': 1200.0, 'duree_min': 60},
        {'nom': 'Lavage Extérieur', 'prix': 300.0, 'duree_min': 20},
        {'nom': 'Lavage Intérieur', 'prix': 400.0, 'duree_min': 25},
        {'nom': 'Polissage', 'prix': 1500.0, 'duree_min': 90},
        {'nom': 'Shampoing Sièges', 'prix': 600.0, 'duree_min': 40},
        {'nom': 'Traitement Cuir', 'prix': 1000.0, 'duree_min': 50},
    ]
    
    created_count = 0
    for data in prestations_data:
        if not PrestationAutoModel.objects.filter(nom=data['nom']).exists():
            PrestationAutoService.create_prestation(data)
            print(f"  ✅ {data['nom']} - {data['prix']} MRU")
            created_count += 1
        else:
            print(f"  ℹ️  {data['nom']} déjà existant")
    
    print(f"  📊 {created_count} prestation(s) auto créée(s)")
    return created_count

def create_types_meuble():
    """Crée des types de meubles de test"""
    print("\n🛋️ Création des types de meubles...")
    
    from apps.tarifs.models import TypeMeubleModel
    from apps.tarifs.services import TypeMeubleService
    
    types_data = [
        {'nom': 'Canapé 2 places'},
        {'nom': 'Canapé 3 places'},
        {'nom': 'Canapé d\'angle'},
        {'nom': 'Fauteuil'},
        {'nom': 'Pouf'},
        {'nom': 'Matelas 1 personne'},
        {'nom': 'Matelas 2 personnes'},
        {'nom': 'Matelas Queen'},
        {'nom': 'Matelas King'},
        {'nom': 'Tapis'},
        {'nom': 'Rideaux'},
        {'nom': 'Coussins'},
    ]
    
    created_count = 0
    for data in types_data:
        if not TypeMeubleModel.objects.filter(nom=data['nom']).exists():
            TypeMeubleService.create_type_meuble(data)
            print(f"  ✅ {data['nom']}")
            created_count += 1
        else:
            print(f"  ℹ️  {data['nom']} déjà existant")
    
    print(f"  📊 {created_count} type(s) de meuble créé(s)")
    return created_count

def create_prestations_meuble():
    """Crée des prestations meuble de test"""
    print("\n🧼 Création des prestations meuble...")
    
    from apps.tarifs.models import PrestationMeubleModel
    from apps.tarifs.services import PrestationMeubleService
    
    prestations_data = [
        {'nom': 'Lavage Standard'},
        {'nom': 'Lavage Intensif'},
        {'nom': 'Shampoing'},
        {'nom': 'Désinfection'},
        {'nom': 'Imperméabilisation'},
        {'nom': 'Séchage'},
    ]
    
    created_count = 0
    for data in prestations_data:
        if not PrestationMeubleModel.objects.filter(nom=data['nom']).exists():
            PrestationMeubleService.create_prestation(data)
            print(f"  ✅ {data['nom']}")
            created_count += 1
        else:
            print(f"  ℹ️  {data['nom']} déjà existant")
    
    print(f"  📊 {created_count} prestation(s) meuble créée(s)")
    return created_count

def create_tarifs_meuble():
    """Crée des tarifs meuble de test"""
    print("\n💰 Création des tarifs meuble...")
    
    from apps.tarifs.models import TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel
    from apps.tarifs.services import TarifMeubleService
    
    # Tarifs par défaut (MRU/m²)
    tarifs_defaults = {
        'Lavage Standard': 400,
        'Lavage Intensif': 600,
        'Shampoing': 300,
        'Désinfection': 500,
        'Imperméabilisation': 800,
        'Séchage': 200,
    }
    
    created_count = 0
    types_meuble = TypeMeubleModel.objects.all()
    prestations_meuble = PrestationMeubleModel.objects.all()
    
    for type_meuble in types_meuble:
        for prestation in prestations_meuble:
            if not TarifMeubleModel.objects.filter(
                type_meuble=type_meuble, 
                prestation=prestation
            ).exists():
                tarif_data = {
                    'type_meuble': type_meuble,
                    'prestation': prestation,
                    'prix_m2': tarifs_defaults.get(prestation.nom, 500)
                }
                TarifMeubleService.create_tarif(tarif_data)
                created_count += 1
    
    print(f"  📊 {created_count} tarif(s) meuble créé(s)")
    return created_count

def create_clients_test():
    """Crée des clients de test"""
    print("\n👥 Création des clients de test...")
    
    from apps.clients.models import ClientModel
    from apps.clients.services import ClientService
    
    clients_data = [
        {'nom': 'Ahmed Mohamed', 'telephone': '22 123 456', 'adresse': 'Nouakchott, Tevragh Zeina'},
        {'nom': 'Fatima Mint', 'telephone': '22 234 567', 'adresse': 'Nouakchott, Ksar'},
        {'nom': 'Baba Ould', 'telephone': '22 345 678', 'adresse': 'Nouakchott, Dar Naïm'},
        {'nom': 'Aichata Mint', 'telephone': '22 456 789', 'adresse': 'Nouakchott, El Mina'},
        {'nom': 'Mohamed Salem', 'telephone': '22 567 890', 'adresse': 'Nouakchott, Toujounine'},
    ]
    
    created_count = 0
    for data in clients_data:
        if not ClientModel.objects.filter(telephone=data['telephone']).exists():
            ClientService.create_client(data)
            print(f"  ✅ {data['nom']} - {data['telephone']}")
            created_count += 1
        else:
            print(f"  ℹ️  {data['nom']} déjà existant")
    
    print(f"  📊 {created_count} client(s) créé(s)")
    return created_count

def main():
    """Fonction principale"""
    print("🚀 CRÉATION DES DONNÉES DE TEST")
    print("=" * 50)
    
    total_created = 0
    
    # Créer les différentes données
    total_created += create_prestations_auto()
    total_created += create_types_meuble()
    total_created += create_prestations_meuble()
    total_created += create_tarifs_meuble()
    total_created += create_clients_test()
    
    print("\n" + "=" * 50)
    print(f"📊 Total: {total_created} éléments créés")
    print("✅ Données de test créées avec succès !")
    print("\n🎯 Vous pouvez maintenant tester:")
    print("  • http://127.0.0.1:8000/lavage-auto/nouveau/")
    print("  • http://127.0.0.1:8000/lavage-meuble/domicile/nouveau/")
    print("=" * 50)

if __name__ == '__main__':
    main()
