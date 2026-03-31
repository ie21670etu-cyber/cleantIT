from django.db import migrations

def create_initial_tarif_data(apps, schema_editor):
    """Créer les données initiales pour les tarifs de meubles"""
    
    TypeMeubleModel = apps.get_model('tarifs', 'TypeMeubleModel')
    PrestationMeubleModel = apps.get_model('tarifs', 'PrestationMeubleModel')
    TarifMeubleModel = apps.get_model('tarifs', 'TarifMeubleModel')
    
    # Créer les types de meubles
    types_data = [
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
    
    created_types = {}
    for type_data in types_data:
        type_obj, created = TypeMeubleModel.objects.get_or_create(
            nom=type_data["nom"],
            defaults={'actif': True}
        )
        created_types[type_data["nom"]] = type_obj
    
    # Créer les prestations meublé
    prestations_data = [
        {"nom": "Lavage simple"},
        {"nom": "Lavage profond"},
        {"nom": "Imperméabilisation"},
        {"nom": "Nettoyage vapeur"},
        {"nom": "Décoloration"},
    ]
    
    created_prestations = {}
    for prestation_data in prestations_data:
        prestation_obj, created = PrestationMeubleModel.objects.get_or_create(
            nom=prestation_data["nom"],
            defaults={'actif': True}
        )
        created_prestations[prestation_data["nom"]] = prestation_obj
    
    # Créer les tarifs
    tarifs_data = [
        # Lavage simple
        ("Chaise", "Lavage simple", 200),
        ("Canapé 2 places", "Lavage simple", 800),
        ("Canapé 3 places", "Lavage simple", 1200),
        ("Lit simple", "Lavage simple", 600),
        ("Lit double", "Lavage simple", 1000),
        ("Tapis petit", "Lavage simple", 300),
        ("Tapis moyen", "Lavage simple", 500),
        ("Tapis grand", "Lavage simple", 800),
        
        # Lavage profond
        ("Chaise", "Lavage profond", 350),
        ("Canapé 2 places", "Lavage profond", 1200),
        ("Canapé 3 places", "Lavage profond", 1800),
        ("Lit simple", "Lavage profond", 900),
        ("Lit double", "Lavage profond", 1500),
        ("Tapis petit", "Lavage profond", 500),
        ("Tapis moyen", "Lavage profond", 800),
        ("Tapis grand", "Lavage profond", 1200),
        
        # Imperméabilisation
        ("Chaise", "Imperméabilisation", 500),
        ("Canapé 2 places", "Imperméabilisation", 1500),
        ("Canapé 3 places", "Imperméabilisation", 2200),
        ("Lit simple", "Imperméabilisation", 1200),
        ("Lit double", "Imperméabilisation", 2000),
        ("Tapis petit", "Imperméabilisation", 700),
        ("Tapis moyen", "Imperméabilisation", 1000),
        ("Tapis grand", "Imperméabilisation", 1500),
    ]
    
    for type_nom, prestation_nom, prix in tarifs_data:
        if type_nom in created_types and prestation_nom in created_prestations:
            TarifMeubleModel.objects.get_or_create(
                type_meuble=created_types[type_nom],
                prestation=created_prestations[prestation_nom],
                defaults={'prix_m2': prix, 'actif': True}
            )

def reverse_initial_tarif_data(apps, schema_editor):
    """Supprimer les données initiales"""
    TypeMeubleModel = apps.get_model('tarifs', 'TypeMeubleModel')
    PrestationMeubleModel = apps.get_model('tarifs', 'PrestationMeubleModel')
    TarifMeubleModel = apps.get_model('tarifs', 'TarifMeubleModel')
    
    TarifMeubleModel.objects.all().delete()
    TypeMeubleModel.objects.all().delete()
    PrestationMeubleModel.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('tarifs', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_initial_tarif_data, reverse_initial_tarif_data),
    ]
