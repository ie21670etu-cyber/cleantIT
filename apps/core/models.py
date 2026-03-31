from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class AgenceModel(models.Model):
    nom = models.CharField(max_length=100)
    adresse = models.CharField(max_length=200)
    telephone = models.CharField(max_length=20)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Agence"
        verbose_name_plural = "Agences"

    def __str__(self):
        return self.nom


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('super_admin', 'Super Admin'),
        ('admin', 'Administrateur'),
        ('manager', 'Manager'),
        ('receptionniste', 'Réceptionniste'),
        ('employe', 'Employé'),
        ('caissier', 'Caissier'),
    ]
    
    DEPARTEMENT_CHOICES = [
        ('administration', 'Administration'),
        ('operations', 'Opérations'),
        ('caisse', 'Caisse'),
        ('lavage_auto', 'Lavage Auto'),
        ('lavage_meuble', 'Lavage Meuble'),
        ('rapports', 'Rapports'),
    ]
    
    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='userprofile'
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='receptionniste'
    )
    department = models.CharField(
        max_length=20,
        choices=DEPARTEMENT_CHOICES,
        blank=True,
        null=True
    )
    agence = models.ForeignKey(
        AgenceModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )
    telephone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    photo = models.ImageField(
        upload_to='photos/profils/',
        blank=True,
        null=True
    )
    date_embauche = models.DateField(
        blank=True,
        null=True
    )
    salaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    actif = models.BooleanField(
        default=True
    )
    dernier_connexion = models.DateTimeField(
        blank=True,
        null=True
    )
    permissions_speciales = models.JSONField(
        default=dict,
        blank=True,
        help_text="Permissions spéciales au format JSON"
    )

    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

    def clean(self):
        """Validation du modèle"""
        if self.role == 'super_admin' and not self.user.is_superuser:
            raise ValidationError("Seul un superutilisateur peut avoir le rôle Super Admin")

    def has_permission(self, permission):
        """Vérifie si l'utilisateur a une permission spécifique"""
        if self.user.is_superuser:
            return True
        
        # Vérifier les permissions spéciales
        if self.permissions_speciales and permission in self.permissions_speciales:
            return self.permissions_speciales[permission]
        
        # Vérifier les permissions basées sur le rôle
        role_permissions = self.get_role_permissions()
        return permission in role_permissions

    def get_role_permissions(self):
        """Retourne les permissions basées sur le rôle"""
        permissions_map = {
            'super_admin': ['all'],
            'admin': [
                'view_dashboard', 'manage_users', 'manage_settings',
                'view_reports', 'manage_all_modules'
            ],
            'manager': [
                'view_dashboard', 'manage_team', 'view_reports',
                'manage_operations', 'approve_transactions'
            ],
            'receptionniste': [
                'create_commands', 'view_commands', 'manage_clients',
                'process_payments'
            ],
            'employe': [
                'view_own_commands', 'update_status', 'view_clients'
            ],
            'caissier': [
                'view_transactions', 'process_payments', 'manage_cash',
                'view_reports'
            ]
        }
        return permissions_map.get(self.role, [])

    def can_access_module(self, module):
        """Vérifie si l'utilisateur peut accéder à un module"""
        if self.user.is_superuser:
            return True
        
        module_permissions = {
            'dashboard': ['super_admin', 'admin', 'manager'],
            'users': ['super_admin', 'admin'],
            'employes': ['super_admin', 'admin', 'manager'],
            'clients': ['super_admin', 'admin', 'manager', 'receptionniste', 'employe'],
            'lavage_auto': ['super_admin', 'admin', 'manager', 'receptionniste', 'employe'],
            'lavage_meuble': ['super_admin', 'admin', 'manager', 'receptionniste', 'employe'],
            'caisse': ['super_admin', 'admin', 'manager', 'caissier'],
            'rapports': ['super_admin', 'admin', 'manager'],
            'settings': ['super_admin', 'admin']
        }
        
        return self.role in module_permissions.get(module, [])

    def update_last_login(self):
        """Met à jour la date de dernière connexion"""
        from django.utils import timezone
        self.dernier_connexion = timezone.now()
        self.save(update_fields=['dernier_connexion'])


class JournalActionModel(models.Model):
    utilisateur = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True
    )
    action = models.CharField(max_length=100)
    module = models.CharField(max_length=50)
    reference = models.CharField(
        max_length=50,
        blank=True
    )
    detail = models.TextField(blank=True)
    date_heure = models.DateTimeField(auto_now_add=True)
    adresse_ip = models.GenericIPAddressField(
        blank=True,
        null=True
    )
    user_agent = models.TextField(
        blank=True
    )

    class Meta:
        verbose_name = "Journal d'action"
        verbose_name_plural = "Journal des actions"
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.utilisateur} - {self.action} - {self.date_heure}"


class PermissionModel(models.Model):
    """Modèle pour gérer les permissions personnalisées"""
    nom = models.CharField(
        max_length=100,
        unique=True
    )
    code = models.CharField(
        max_length=50,
        unique=True
    )
    description = models.TextField(
        blank=True
    )
    roles_autorises = models.JSONField(
        default=list,
        help_text="Liste des rôles autorisés"
    )
    actif = models.BooleanField(
        default=True
    )
    date_creation = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"

    def __str__(self):
        return self.nom


class UserSessionModel(models.Model):
    """Modèle pour suivre les sessions utilisateur"""
    utilisateur = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE
    )
    session_key = models.CharField(
        max_length=40
    )
    adresse_ip = models.GenericIPAddressField()
    user_agent = models.TextField(
        blank=True
    )
    date_debut = models.DateTimeField(
        auto_now_add=True
    )
    date_fin = models.DateTimeField(
        blank=True,
        null=True
    )
    actif = models.BooleanField(
        default=True
    )

    class Meta:
        verbose_name = "Session utilisateur"
        verbose_name_plural = "Sessions utilisateurs"

    def __str__(self):
        return f"{self.utilisateur} - {self.session_key[:8]}"
