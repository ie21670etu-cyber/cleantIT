from django import forms
from apps.tarifs.models import TypeMeubleModel, PrestationMeubleModel


class TypeMeubleForm(forms.ModelForm):
    class Meta:
        model = TypeMeubleModel
        fields = ['nom', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du type de meuble'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }


class PrestationMeubleForm(forms.ModelForm):
    class Meta:
        model = PrestationMeubleModel
        fields = ['nom', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la prestation'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }


class TarifMeubleForm(forms.ModelForm):
    class Meta:
        model = TarifMeubleModel
        fields = ['type_meuble', 'prestation', 'prix_m2']
        widgets = {
            'type_meuble': forms.Select(attrs={'class': 'form-select'}),
            'prestation': forms.Select(attrs={'class': 'form-select'}),
            'prix_m2': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'})
        }


class PrestationAutoForm(forms.ModelForm):
    class Meta:
        model = PrestationAutoModel
        fields = ['nom', 'prix', 'duree_min', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la prestation'}),
            'prix': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'duree_min': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }
