from apps.tarifs.models import PrestationAutoModel, TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel


class PrestationAutoRepository:
    """Repository pour les opérations sur les prestations auto"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les prestations auto actives"""
        return PrestationAutoModel.objects.filter(actif=True).order_by('prix')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une prestation auto par son ID"""
        try:
            return PrestationAutoModel.objects.get(pk=pk, actif=True)
        except PrestationAutoModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle prestation auto"""
        return PrestationAutoModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une prestation auto"""
        prestation = PrestationAutoRepository.get_by_id(pk)
        if prestation:
            for key, value in data.items():
                setattr(prestation, key, value)
            prestation.save()
        return prestation
    
    @staticmethod
    def delete(pk):
        """Supprime (désactive) une prestation auto"""
        prestation = PrestationAutoRepository.get_by_id(pk)
        if prestation:
            prestation.actif = False
            prestation.save()
        return prestation


class TypeMeubleRepository:
    """Repository pour les opérations sur les types de meubles"""
    
    @staticmethod
    def get_all():
        """Récupère tous les types de meubles actifs"""
        return TypeMeubleModel.objects.filter(actif=True).order_by('nom')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un type de meuble par son ID"""
        try:
            return TypeMeubleModel.objects.get(pk=pk, actif=True)
        except TypeMeubleModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée un nouveau type de meuble"""
        return TypeMeubleModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un type de meuble"""
        type_meuble = TypeMeubleRepository.get_by_id(pk)
        if type_meuble:
            for key, value in data.items():
                setattr(type_meuble, key, value)
            type_meuble.save()
        return type_meuble
    
    @staticmethod
    def delete(pk):
        """Supprime (désactive) un type de meuble"""
        type_meuble = TypeMeubleRepository.get_by_id(pk)
        if type_meuble:
            type_meuble.actif = False
            type_meuble.save()
        return type_meuble


class PrestationMeubleRepository:
    """Repository pour les opérations sur les prestations meublé"""
    
    @staticmethod
    def get_all():
        """Récupère toutes les prestations meublé actives"""
        return PrestationMeubleModel.objects.filter(actif=True).order_by('nom')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère une prestation meublé par son ID"""
        try:
            return PrestationMeubleModel.objects.get(pk=pk, actif=True)
        except PrestationMeubleModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée une nouvelle prestation meublé"""
        return PrestationMeubleModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour une prestation meublé"""
        prestation = PrestationMeubleRepository.get_by_id(pk)
        if prestation:
            for key, value in data.items():
                setattr(prestation, key, value)
            prestation.save()
        return prestation
    
    @staticmethod
    def delete(pk):
        """Supprime (désactive) une prestation meublé"""
        prestation = PrestationMeubleRepository.get_by_id(pk)
        if prestation:
            prestation.actif = False
            prestation.save()
        return prestation


class TarifMeubleRepository:
    """Repository pour les opérations sur les tarifs meublé"""
    
    @staticmethod
    def get_all():
        """Récupère tous les tarifs meublé actifs"""
        return TarifMeubleModel.objects.filter(actif=True).select_related(
            'type_meuble', 'prestation'
        ).order_by('type_meuble__nom', 'prestation__nom')
    
    @staticmethod
    def get_by_id(pk):
        """Récupère un tarif meublé par son ID"""
        try:
            return TarifMeubleModel.objects.get(pk=pk, actif=True)
        except TarifMeubleModel.DoesNotExist:
            return None
    
    @staticmethod
    def get_by_type_and_prestation(type_meuble_id, prestation_id):
        """Récupère un tarif par type et prestation"""
        try:
            return TarifMeubleModel.objects.get(
                type_meuble_id=type_meuble_id,
                prestation_id=prestation_id,
                actif=True
            )
        except TarifMeubleModel.DoesNotExist:
            return None
    
    @staticmethod
    def create(data):
        """Crée un nouveau tarif meublé"""
        return TarifMeubleModel.objects.create(**data)
    
    @staticmethod
    def update(pk, data):
        """Met à jour un tarif meublé"""
        tarif = TarifMeubleRepository.get_by_id(pk)
        if tarif:
            for key, value in data.items():
                setattr(tarif, key, value)
            tarif.save()
        return tarif
    
    @staticmethod
    def delete(pk):
        """Supprime (désactive) un tarif meublé"""
        tarif = TarifMeubleRepository.get_by_id(pk)
        if tarif:
            tarif.actif = False
            tarif.save()
        return tarif
    
    @staticmethod
    def get_by_type_meuble(type_meuble_id):
        """Récupère les tarifs pour un type de meuble"""
        return TarifMeubleModel.objects.filter(
            type_meuble_id=type_meuble_id,
            actif=True
        ).select_related('prestation').order_by('prestation__nom')
    
    @staticmethod
    def get_prix_m2(type_meuble_id, prestation_id):
        """Récupère le prix au m² pour un type et une prestation"""
        tarif = TarifMeubleRepository.get_by_type_and_prestation(
            type_meuble_id, prestation_id
        )
        return tarif.prix_m2 if tarif else 0
