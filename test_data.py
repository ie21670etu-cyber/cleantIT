#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from apps.tarifs.models import TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel

def create_test_data():
    print("Création des données de test...")
    
    # Créer des types de meubles
    types_meubles = [
        {"nom": "Chaise"},
        {"nom": "Canapé 2 places"},
        {"nom": "Canapé 3 places"},
        {"nom": "Lit simple"},
        {"nom": "Lit double"},
        {"nom": "Tapis petit"},
        {"nom": "Tapis moyen"},
        {"nom": "Tapis grand"},
        {"nom": "Fauteuil"},
        {"nom": "Pouf"},
    ]
    
    for type_data in types_meubles:
        type_obj, created = TypeMeubleModel.objects.get_or_create(
            nom=type_data["nom"],
            defaults={'actif': True}
        )
        if created:
            print(f"Créé: {type_obj.nom}")
    
    # Créer des prestations meublé
    prestations = [
        {"nom": "Lavage simple"},
        {"nom": "Lavage profond"},
        {"nom": "Imperméabilisation"},
        {"nom": "Nettoyage vapeur"},
        {"nom": "Décoloration"},
    ]
    
    for prestation_data in prestations:
        prestation_obj, created = PrestationMeubleModel.objects.get_or_create(
            nom=prestation_data["nom"],
            defaults={'actif': True}
        )
        if created:
            print(f"Créé: {prestation_obj.nom}")
    
    # Créer des tarifs
    types = TypeMeubleModel.objects.filter(actif=True)
    prestations = PrestationMeubleModel.objects.filter(actif=True)
    
    tarifs_data = [
        # Lavage simple
        {"type": "Chaise", "prestation": "Lavage simple", "prix": 200},
        {"type": "Canapé 2 places", "prestation": "Lavage simple", "prix": 800},
        {"type": "Canapé 3 places", "prestation": "Lavage simple", "prix": 1200},
        {"type": "Lit simple", "prestation": "Lavage simple", "prix": 600},
        {"type": "Lit double", "prestation": "Lavage simple", "prix": 1000},
        {"type": "Tapis petit", "prestation": "Lavage simple", "prix": 300},
        {"type": "Tapis moyen", "prestation": "Lavage simple", "prix": 500},
        {"type": "Tapis grand", "prestation": "Lavage simple", "prix": 800},
        
        # Lavage profond
        {"type": "Chaise", "prestation": "Lavage profond", "prix": 350},
        {"type": "Canapé 2 places", "prestation": "Lavage profond", "prix": 1200},
        {"type": "Canapé 3 places", "prestation": "Lavage profond", "prix": 1800},
        {"type": "Lit simple", "prestation": "Lavage profond", "prix": 900},
        {"type": "Lit double", "prestation": "Lavage profond", "prix": 1500},
        {"type": "Tapis petit", "prestation": "Lavage profond", "prix": 500},
        {"type": "Tapis moyen", "prestation": "Lavage profond", "prix": 800},
        {"type": "Tapis grand", "prestation": "Lavage profond", "prix": 1200},
        
        # Imperméabilisation
        {"type": "Chaise", "prestation": "Imperméabilisation", "prix": 500},
        {"type": "Canapé 2 places", "prestation": "Imperméabilisation", "prix": 1500},
        {"type": "Canapé 3 places", "prestation": "Imperméabilisation", "prix": 2200},
        {"type": "Lit simple", "prestation": "Imperméabilisation", "prix": 1200},
        {"type": "Lit double", "prestation": "Imperméabilisation", "prix": 2000},
        {"type": "Tapis petit", "prestation": "Imperméabilisation", "prix": 700},
        {"type": "Tapis moyen", "prestation": "Imperméabilisation", "prix": 1000},
        {"type": "Tapis grand", "prestation": "Imperméabilisation", "prix": 1500},
    ]
    
    for tarif_data in tarifs_data:
        try:
            type_obj = types.get(nom=tarif_data["type"])
            prestation_obj = prestations.get(nom=tarif_data["prestation"])
            
            if type_obj and prestation_obj:
                tarif_obj, created = TarifMeubleModel.objects.get_or_create(
                    type_meuble=type_obj,
                    prestation=prestation_obj,
                    defaults={'prix_m2': tarif_data["prix"], 'actif': True}
                )
                if created:
                    print(f"Créé tarif: {type_obj.nom} - {prestation_obj.nom} = {tarif_data['prix']} MRU/m²")
        except Exception as e:
            print(f"Erreur création tarif {tarif_data}: {e}")
    
    print("\nDonnées de test créées avec succès!")
    print(f"Types de meubles: {TypeMeubleModel.objects.count()}")
    print(f"Prestations: {PrestationMeubleModel.objects.count()}")
    print(f"Tarifs: {TarifMeubleModel.objects.count()}")

if __name__ == "__main__":
    create_test_data()
