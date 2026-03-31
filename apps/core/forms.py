from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, AgenceModel


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['user', 'role', 'agence']
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'agence': forms.Select(attrs={'class': 'form-select'})
        }


class AgenceForm(forms.ModelForm):
    class Meta:
        model = AgenceModel
        fields = ['nom', 'adresse', 'telephone', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de l\'agence'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+222 XX XXX XXX'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }
    
    def clean_nom(self):
        nom = self.cleaned_data.get('nom')
        if nom and len(nom.strip()) < 2:
            raise forms.ValidationError('Le nom doit contenir au moins 2 caractères')
        return nom
    
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if telephone and not telephone.startswith('+222'):
            raise forms.ValidationError('Le numéro doit commencer par +222')
        return telephone


class UserCreationForm(forms.ModelForm):
    """Formulaire pour créer un utilisateur avec profil"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmer le mot de passe'})
    )
    role = forms.ChoiceField(
        choices=[('admin', 'Admin'), ('manager', 'Manager'), ('employee', 'Employé')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    agence = forms.ModelChoiceField(
        queryset=AgenceModel.objects.filter(actif=True),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username and len(username) < 3:
            raise forms.ValidationError('Le nom d\'utilisateur doit contenir au moins 3 caractères')
        return username
    
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Les mots de passe ne correspondent pas')
        return password2
