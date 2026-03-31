from django import forms
from .models import ClientModel


class ClientForm(forms.ModelForm):
    class Meta:
        model = ClientModel
        fields = ['nom', 'telephone', 'adresse', 'agence']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du client'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'agence': forms.Select(attrs={'class': 'form-select'})
        }
    
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if telephone and not telephone.startswith('+222'):
            raise forms.ValidationError('Le numéro doit commencer par +222')
        return telephone
    
    def clean_nom(self):
        nom = self.cleaned_data.get('nom')
        if nom and len(nom.strip()) < 2:
            raise forms.ValidationError('Le nom doit contenir au moins 2 caractères')
        return nom
