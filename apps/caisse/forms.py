from django import forms
from .models import TransactionModel, ClotureCaisseModel
from apps.clients.models import ClientModel
from apps.core.models import AgenceModel


class TransactionForm(forms.ModelForm):
    class Meta:
        model = TransactionModel
        fields = ['client', 'libelle_service', 'montant', 'mode_paiement', 'type_transaction']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'libelle_service': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Description du service'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'type_transaction': forms.Select(attrs={'class': 'form-select'})
        }
    
    def clean_montant(self):
        montant = self.cleaned_data.get('montant')
        if montant and montant <= 0:
            raise forms.ValidationError('Le montant doit être supérieur à 0')
        return montant


class ClotureCaisseForm(forms.ModelForm):
    class Meta:
        model = ClotureCaisseModel
        fields = ['date', 'total_especes', 'total_bankily', 'total_masrivi', 'total_credit', 'cloture_par']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control'}),
            'total_especes': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'}),
            'total_bankily': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'}),
            'total_masrivi': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'}),
            'total_credit': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'}),
            'cloture_par': forms.Select(attrs={'class': 'form-select'})
        }
    
    def clean(self):
        cleaned_data = super().clean()
        
        total_especes = cleaned_data.get('total_especes', 0)
        total_bankily = cleaned_data.get('total_bankily', 0)
        total_masrivi = cleaned_data.get('total_masrivi', 0)
        total_credit = cleaned_data.get('total_credit', 0)
        
        if all(x <= 0 for x in [total_especes, total_bankily, total_masrivi, total_credit]):
            raise forms.ValidationError('Au moins un montant doit être supérieur à 0')
        
        return cleaned_data


class TransactionCreateForm(forms.Form):
    """Formulaire pour créer une transaction rapide"""
    client = forms.ModelChoiceField(
        queryset=ClientModel.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    libelle_service = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Description du service'})
    )
    montant = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '10'})
    )
    mode_paiement = forms.ChoiceField(
        choices=TransactionModel.PAIEMENT_CHOICES,
        initial='especes',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    type_transaction = forms.ChoiceField(
        choices=TransactionModel.TYPE_CHOICES,
        initial='complet',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def clean_montant(self):
        montant = self.cleaned_data.get('montant')
        if montant and montant <= 0:
            raise forms.ValidationError('Le montant doit être supérieur à 0')
        return montant
