from django import forms
from .models import CommandeDomicileModel, CommandeMagasinModel
from apps.clients.models import ClientModel
from apps.tarifs.models import TypeMeubleModel, PrestationMeubleModel


class ArticleForm(forms.Form):
    """Formulaire pour un article de meuble"""
    type_meuble = forms.ModelChoiceField(
        queryset=TypeMeubleModel.objects.filter(actif=True),
        widget=forms.Select(attrs={'class': 'form-select', 'onchange': 'updatePrestations(this.value)'})
    )
    prestation = forms.ModelChoiceField(
        queryset=PrestationMeubleModel.objects.filter(actif=True),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    longueur = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=0.1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Longueur en mètres'})
    )
    largeur = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=0.1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'Largeur en mètres'})
    )
    
    def clean_longueur(self):
        longueur = self.cleaned_data.get('longueur')
        if longueur and longueur <= 0:
            raise forms.ValidationError('La longueur doit être supérieure à 0')
        return longueur
    
    def clean_largeur(self):
        largeur = self.cleaned_data.get('largeur')
        if largeur and largeur <= 0:
            raise forms.ValidationError('La largeur doit être supérieure à 0')
        return largeur


class CommandeDomicileForm(forms.ModelForm):
    class Meta:
        model = CommandeDomicileModel
        fields = ['client', 'adresse', 'date_heure', 'mode_paiement', 'notes']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'date_heure': forms.DateTimeInput(attrs={'class': 'form-control'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes supplémentaires'})
        }
    
    def clean_adresse(self):
        adresse = self.cleaned_data.get('adresse')
        if adresse and len(adresse.strip()) < 10:
            raise forms.ValidationError('L\'adresse doit contenir au moins 10 caractères')
        return adresse


class CommandeMagasinForm(forms.ModelForm):
    class Meta:
        model = CommandeMagasinModel
        fields = ['client', 'date_depot', 'date_prevue', 'mode_paiement', 'avance', 'notes']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'date_depot': forms.DateInput(attrs={'class': 'form-control'}),
            'date_prevue': forms.DateInput(attrs={'class': 'form-control'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'avance': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes supplémentaires'})
        }
    
    def clean_date_prevue(self):
        date_depot = self.cleaned_data.get('date_depot')
        date_prevue = self.cleaned_data.get('date_prevue')
        if date_depot and date_prevue and date_prevue <= date_depot:
            raise forms.ValidationError('La date de retrait doit être postérieure à la date de dépôt')
        return date_prevue
    
    def clean_avance(self):
        avance = self.cleaned_data.get('avance')
        montant_total = self.cleaned_data.get('montant_total', 0)
        if avance and montant_total and avance > montant_total:
            raise forms.ValidationError('L\'avance ne peut pas dépasser le montant total')
        return avance


class CommandeDomicileCreateForm(forms.Form):
    """Formulaire pour créer une commande domicile rapide"""
    nom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du client'})
    )
    telephone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'})
    )
    adresse = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'})
    )
    date_heure = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'class': 'form-control'})
    )
    mode_paiement = forms.ChoiceField(
        choices=CommandeDomicileModel.PAIEMENT_CHOICES,
        initial='especes',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes supplémentaires'})
    )


class CommandeMagasinCreateForm(forms.Form):
    """Formulaire pour créer une commande magasin rapide"""
    nom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du client'})
    )
    telephone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'})
    )
    date_depot = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control'})
    )
    date_prevue = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control'})
    )
    mode_paiement = forms.ChoiceField(
        choices=CommandeMagasinModel.PAIEMENT_CHOICES,
        initial='especes',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    avance = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100', 'placeholder': '0 MRU'})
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
    
    def clean_date_prevue(self):
        date_depot = self.cleaned_data.get('date_depot')
        date_prevue = self.cleaned_data.get('date_prevue')
        if date_depot and date_prevue and date_prevue <= date_depot:
            raise forms.ValidationError('La date de retrait doit être postérieure à la date de dépôt')
        return date_prevue
