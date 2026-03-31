from django import forms
from .models import ObjectifModel
from apps.core.models import AgenceModel


class ObjectifForm(forms.ModelForm):
    class Meta:
        model = ObjectifModel
        fields = ['mois', 'annee', 'objectif_auto', 'objectif_domicile', 'objectif_magasin']
        widgets = {
            'mois': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'annee': forms.NumberInput(attrs={'class': 'form-control', 'min': 2020, 'max': 2030}),
            'objectif_auto': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'}),
            'objectif_domicile': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'}),
            'objectif_magasin': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'})
        }
    
    def clean(self):
        cleaned_data = super().clean()
        
        objectif_auto = cleaned_data.get('objectif_auto', 0)
        objectif_domicile = cleaned_data.get('objectif_domicile', 0)
        objectif_magasin = cleaned_data.get('objectif_magasin', 0)
        
        if all(x <= 0 for x in [objectif_auto, objectif_domicile, objectif_magasin]):
            raise forms.ValidationError('Au moins un objectif doit être supérieur à 0')
        
        return cleaned_data


class ObjectifCreateForm(forms.Form):
    """Formulaire pour créer un objectif mensuel"""
    mois = forms.IntegerField(
        min_value=1,
        max_value=12,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    annee = forms.IntegerField(
        min_value=2020,
        max_value=2030,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    objectif_auto = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'})
    )
    objectif_domicile = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'})
    )
    objectif_magasin = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'})
    )
    agence = forms.ModelChoiceField(
        queryset=AgenceModel.objects.filter(actif=True),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        
        objectif_auto = cleaned_data.get('objectif_auto', 0)
        objectif_domicile = cleaned_data.get('objectif_domicile', 0)
        objectif_magasin = cleaned_data.get('objectif_magasin', 0)
        
        if all(x <= 0 for x in [objectif_auto, objectif_domicile, objectif_magasin]):
            raise forms.ValidationError('Au moins un objectif doit être supérieur à 0')
        
        return cleaned_data
