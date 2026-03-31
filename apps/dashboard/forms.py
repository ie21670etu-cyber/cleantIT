from django import forms


class LoginForm(forms.Form):
    """Formulaire de connexion personnalisé"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom d\'utilisateur',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )


class SearchForm(forms.Form):
    """Formulaire de recherche"""
    query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Rechercher...'
        })
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control'})
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control'})
    )
    statut = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Tous'),
            ('attente', 'En attente'),
            ('en_cours', 'En cours'),
            ('termine', 'Terminé')
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
