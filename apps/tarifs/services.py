from .repositories import (
    PrestationAutoRepository, TypeMeubleRepository, 
    PrestationMeubleRepository, TarifMeubleRepository
)
from apps.core.services import JournalActionService


class PrestationAutoService:
    """Service pour la gestion des prestations auto"""
    
    @staticmethod
    def create_prestation(data, utilisateur=None):
        """Crée une nouvelle prestation auto"""
        prestation = PrestationAutoRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création de prestation auto",
                module="tarifs",
                reference=str(prestation.id),
                detail=f"Création de la prestation {prestation.nom} à {prestation.prix} MRU"
            )
        
        return prestation
    
    @staticmethod
    def update_prestation(pk, data, utilisateur=None):
        """Met à jour une prestation auto"""
        prestation = PrestationAutoRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and prestation:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification de prestation auto",
                module="tarifs",
                reference=str(prestation.id),
                detail=f"Modification de la prestation {prestation.nom}"
            )
        
        return prestation
    
    @staticmethod
    def delete_prestation(pk, utilisateur=None):
        """Supprime une prestation auto"""
        prestation = PrestationAutoRepository.delete(pk)
        
        # Journaliser l'action
        if utilisateur and prestation:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Suppression de prestation auto",
                module="tarifs",
                reference=str(pk),
                detail=f"Suppression de la prestation {prestation.nom}"
            )
        
        return prestation
    
    @staticmethod
    def get_all_prestations():
        """Récupère toutes les prestations auto"""
        return PrestationAutoRepository.get_all()
    
    @staticmethod
    def get_prestation_by_id(pk):
        """Récupère une prestation par ID"""
        return PrestationAutoRepository.get_by_id(pk)


class TypeMeubleService:
    """Service pour la gestion des types de meubles"""
    
    @staticmethod
    def create_type_meuble(data, utilisateur=None):
        """Crée un nouveau type de meuble"""
        type_meuble = TypeMeubleRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création de type de meuble",
                module="tarifs",
                reference=str(type_meuble.id),
                detail=f"Création du type de meuble {type_meuble.nom}"
            )
        
        return type_meuble
    
    @staticmethod
    def update_type_meuble(pk, data, utilisateur=None):
        """Met à jour un type de meuble"""
        type_meuble = TypeMeubleRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and type_meuble:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification de type de meuble",
                module="tarifs",
                reference=str(type_meuble.id),
                detail=f"Modification du type de meuble {type_meuble.nom}"
            )
        
        return type_meuble
    
    @staticmethod
    def delete_type_meuble(pk, utilisateur=None):
        """Supprime un type de meuble"""
        type_meuble = TypeMeubleRepository.delete(pk)
        
        # Journaliser l'action
        if utilisateur and type_meuble:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Suppression de type de meuble",
                module="tarifs",
                reference=str(pk),
                detail=f"Suppression du type de meuble {type_meuble.nom}"
            )
        
        return type_meuble
    
    @staticmethod
    def get_all_types():
        """Récupère tous les types de meubles"""
        return TypeMeubleRepository.get_all()
    
    @staticmethod
    def get_type_by_id(pk):
        """Récupère un type de meuble par ID"""
        return TypeMeubleRepository.get_by_id(pk)


class PrestationMeubleService:
    """Service pour la gestion des prestations meublé"""
    
    @staticmethod
    def create_prestation(data, utilisateur=None):
        """Crée une nouvelle prestation meublé"""
        prestation = PrestationMeubleRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création de prestation meublé",
                module="tarifs",
                reference=str(prestation.id),
                detail=f"Création de la prestation meublé {prestation.nom}"
            )
        
        return prestation
    
    @staticmethod
    def update_prestation(pk, data, utilisateur=None):
        """Met à jour une prestation meublé"""
        prestation = PrestationMeubleRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and prestation:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification de prestation meublé",
                module="tarifs",
                reference=str(prestation.id),
                detail=f"Modification de la prestation meublé {prestation.nom}"
            )
        
        return prestation
    
    @staticmethod
    def delete_prestation(pk, utilisateur=None):
        """Supprime une prestation meublé"""
        prestation = PrestationMeubleRepository.delete(pk)
        
        # Journaliser l'action
        if utilisateur and prestation:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Suppression de prestation meublé",
                module="tarifs",
                reference=str(pk),
                detail=f"Suppression de la prestation meublé {prestation.nom}"
            )
        
        return prestation
    
    @staticmethod
    def get_all_prestations():
        """Récupère toutes les prestations meublé"""
        return PrestationMeubleRepository.get_all()
    
    @staticmethod
    def get_prestation_by_id(pk):
        """Récupère une prestation meublé par ID"""
        return PrestationMeubleRepository.get_by_id(pk)


class TarifMeubleService:
    """Service pour la gestion des tarifs meublé"""
    
    @staticmethod
    def create_tarif(data, utilisateur=None):
        """Crée un nouveau tarif meublé"""
        tarif = TarifMeubleRepository.create(data)
        
        # Journaliser l'action
        if utilisateur:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Création de tarif meublé",
                module="tarifs",
                reference=str(tarif.id),
                detail=f"Création du tarif {tarif.type_meuble.nom} - {tarif.prestation.nom} à {tarif.prix_m2} MRU/m²"
            )
        
        return tarif
    
    @staticmethod
    def update_tarif(pk, data, utilisateur=None):
        """Met à jour un tarif meublé"""
        tarif = TarifMeubleRepository.update(pk, data)
        
        # Journaliser l'action
        if utilisateur and tarif:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Modification de tarif meublé",
                module="tarifs",
                reference=str(tarif.id),
                detail=f"Modification du tarif {tarif.type_meuble.nom} - {tarif.prestation.nom}"
            )
        
        return tarif
    
    @staticmethod
    def delete_tarif(pk, utilisateur=None):
        """Supprime un tarif meublé"""
        tarif = TarifMeubleRepository.delete(pk)
        
        # Journaliser l'action
        if utilisateur and tarif:
            JournalActionService.log_action(
                utilisateur=utilisateur,
                action="Suppression de tarif meublé",
                module="tarifs",
                reference=str(pk),
                detail=f"Suppression du tarif {tarif.type_meuble.nom} - {tarif.prestation.nom}"
            )
        
        return tarif
    
    @staticmethod
    def get_all_tarifs():
        """Récupère tous les tarifs meublé"""
        return TarifMeubleRepository.get_all()
    
    @staticmethod
    def get_tarif_by_id(pk):
        """Récupère un tarif meublé par ID"""
        return TarifMeubleRepository.get_by_id(pk)
    
    @staticmethod
    def get_tarifs_by_type_meuble(type_meuble_id):
        """Récupère les tarifs pour un type de meuble (optimisé)"""
        return TarifMeubleRepository.get_by_type_meuble(type_meuble_id).filter(actif=True)
    
    @staticmethod
    def get_prix_m2(type_meuble_id, prestation_id):
        """Récupère le prix au m² pour un type et une prestation"""
        try:
            return TarifMeubleRepository.get_prix_m2(type_meuble_id, prestation_id)
        except Exception:
            # Si pas de tarif trouvé, retourner un prix par défaut
            return 500.0
    
    @staticmethod
    def calculate_price(type_meuble_id, prestation_id, longueur, largeur):
        """Calcule le prix pour un article"""
        prix_m2 = TarifMeubleService.get_prix_m2(type_meuble_id, prestation_id)
        surface = longueur * largeur
        return surface * prix_m2
    
    @staticmethod
    def get_tarif_matrix():
        """Génère une matrice des tarifs pour affichage"""
        types = TypeMeubleService.get_all_types()
        prestations = PrestationMeubleService.get_all_prestations()
        
        matrix = []
        for type_meuble in types:
            row = {'type': type_meuble, 'tarifs': {}}
            for prestation in prestations:
                tarif = TarifMeubleRepository.get_by_type_and_prestation(
                    type_meuble.id, prestation.id
                )
                row['tarifs'][prestation.id] = tarif.prix_m2 if tarif else 0
            matrix.append(row)
        
        return matrix, prestations
