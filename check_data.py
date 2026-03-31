import os
import sys
sys.path.append('d:/cleanCleanit')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

import django
django.setup()

from apps.tarifs.models import TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel

print("=== Vérification des données ===")
print(f"Types de meubles: {TypeMeubleModel.objects.count()}")
print(f"Prestations meublé: {PrestationMeubleModel.objects.count()}")
print(f"Tarifs: {TarifMeubleModel.objects.count()}")

if TypeMeubleModel.objects.exists():
    print("\nTypes disponibles:")
    for t in TypeMeubleModel.all()[:5]:
        print(f"  - {t.nom}")

if PrestationMeubleModel.objects.exists():
    print("\nPrestations disponibles:")
    for p in PrestationMeubleModel.all()[:5]:
        print(f"  - {p.nom}")

if TarifMeubleModel.objects.exists():
    print("\nPremiers tarifs:")
    for t in TarifMeubleModel.all()[:5]:
        print(f"  - {t.type_meuble.nom} / {t.prestation.nom} = {t.prix_m2} MRU/m²")
else:
    print("\n⚠️  Aucun tarif trouvé - c'est le problème !")
