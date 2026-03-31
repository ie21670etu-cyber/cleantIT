from django import forms
from .models import EmployeModel, PointageModel
from apps.core.models import AgenceModel


class EmployeForm(forms.ModelForm):
    class Meta:
        model = EmployeModel
        fields = ['nom_complet', 'telephone', 'role', 'salaire', 'date_embauche', 'actif', 'agence']
        widgets = {
            'nom_complet': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom complet'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'salaire': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'date_embauche': forms.DateInput(attrs={'class': 'form-control'}),
            'agence': forms.Select(attrs={'class': 'form-select'})
        }
    
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if telephone and not telephone.startswith('+222'):
            raise forms.ValidationError('Le numéro doit commencer par +222')
        return telephone
    
    def clean_salaire(self):
        salaire = self.cleaned_data.get('salaire')
        if salaire and salaire <= 0:
            raise forms.ValidationError('Le salaire doit être supérieur à 0')
        return salaire


class PointageForm(forms.ModelForm):
    class Meta:
        model = PointageModel
        fields = ['employe', 'date', 'heure_arrivee', 'heure_depart']
        widgets = {
            'employe': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'class': 'form-control'}),
            'heure_arrivee': forms.TimeInput(attrs={'class': 'form-control'}),
            'heure_depart': forms.TimeInput(attrs={'class': 'form-control'})
        }
    
    def clean(self):
        cleaned_data = super().clean()
        heure_arrivee = cleaned_data.get('heure_arrivee')
        heure_depart = cleaned_data.get('heure_depart')
        
        if heure_arrivee and heure_depart and heure_depart <= heure_arrivee:
            raise forms.ValidationError('L\'heure de départ doit être postérieure à l\'heure d\'arrivée')
        
        return cleaned_data


class EmployeCreateForm(forms.Form):
    """Formulaire pour créer un employé rapide"""
    nom_complet = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom complet'})
    )
    telephone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'})
    )
    role = forms.ChoiceField(
        choices=EmployeModel.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    salaire = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'})
    )
    date_embauche = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control'})
    )
    agence = forms.ModelChoiceField(
        queryset=AgenceModel.objects.filter(actif=True),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if telephone and not telephone.startswith('+222'):
            raise forms.ValidationError('Le numéro doit commencer par +222')
        return telephone
