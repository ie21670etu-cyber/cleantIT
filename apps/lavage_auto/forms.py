from django import forms
from .models import CommandeAutoModel
from apps.tarifs.models import PrestationAutoModel


class CommandeAutoForm(forms.ModelForm):
    class Meta:
        model = CommandeAutoModel
        fields = ['client', 'prestation', 'vehicule', 'plaque', 'date_heure', 'mode_paiement', 'notes']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'prestation': forms.Select(attrs={'class': 'form-select'}),
            'vehicule': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Marque et modèle'}),
            'plaque': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Plaque d\'immatriculation'}),
            'date_heure': forms.DateTimeInput(attrs={'class': 'form-control'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes supplémentaires'})
        }
    
    def clean_plaque(self):
        plaque = self.cleaned_data.get('plaque')
        # Plus de validation de format - accepte n'importe quel format
        return plaque
    
    def clean_vehicule(self):
        vehicule = self.cleaned_data.get('vehicule')
        if vehicule and len(vehicule.strip()) < 3:
            raise forms.ValidationError('Le véhicule doit contenir au moins 3 caractères')
        return vehicule


class CommandeAutoCreateForm(forms.Form):
    """Formulaire pour créer une commande auto rapide"""
    nom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du client'})
    )
    telephone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'})
    )
    prestation = forms.ModelChoiceField(
        queryset=PrestationAutoModel.objects.filter(actif=True),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    vehicule = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Marque et modèle'})
    )
    plaque = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Plaque d\'immatriculation (optionnel)'}),
    )
    mode_paiement = forms.ChoiceField(
        choices=CommandeAutoModel.PAIEMENT_CHOICES,
        initial='especes',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes supplémentaires'})
    )
    
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if telephone and not telephone.startswith('+222'):
            raise forms.ValidationError('Le numéro doit commencer par +222')
        return telephone
    
    def clean_plaque(self):
        plaque = self.cleaned_data.get('plaque')
        # Plus de validation de format - accepte n'importe quel format
        return plaque
