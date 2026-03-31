# Guide d'utilisation du Système de Permissions

## 📋 Tableau des Permissions par Module

| Module | Super Admin | Manager | Réceptionniste | Mixin à utiliser |
|--------|-------------|---------|----------------|----------------|
| dashboard | ✅ | ✅ | ❌ | `DashboardPermissionMixin` |
| clients | ✅ | ✅ | ✅ | `ClientsPermissionMixin` |
| lavage_auto | ✅ | ✅ | ✅ | `LavageAutoPermissionMixin` |
| lavage_meuble | ✅ | ✅ | ✅ | `LavageMeublePermissionMixin` |
| caisse | ✅ | ✅ | ❌ | `CaissePermissionMixin` |
| rapports | ✅ | ✅ | ❌ | `RapportsPermissionMixin` |
| employes | ✅ | ✅ | ❌ | `EmployesPermissionMixin` |
| tarifs | ✅ | ✅ | ❌ | `TarifsPermissionMixin` |

## 🔄 Flux Complet de Permissions

```
Utilisateur se connecte → LoginRequiredMixin vérifie
Accède à une page → RoleRequiredMixin vérifie le rôle
Permission OK → Affiche la page
Permission KO → Redirection vers access_denied
```

## 🎯 Comment utiliser les permissions

### 1. Avec les Mixins (recommandé)

```python
# Dans apps/lavage_auto/views.py
from apps.core.permission_mixins import LavageAutoPermissionMixin

class LavageAutoListView(LavageAutoPermissionMixin, ListView):
    template_name = 'lavage_auto/list.html'
    model = CommandeAuto
    
    def get_queryset(self):
        return CommandeAuto.objects.all()

class LavageAutoDetailView(LavageAutoPermissionMixin, DetailView):
    template_name = 'lavage_auto/detail.html'
    model = CommandeAuto
```

### 2. Avec les Décorateurs

```python
# Dans apps/lavage_auto/views.py
from apps.core.permission_decorators import lavage_auto_required

@lavage_auto_required
def create_commande(request):
    if request.method == 'POST':
        # Logique de création
        pass
    return render(request, 'lavage_auto/create.html')
```

### 3. Avec les Mixins de base

```python
# Dans apps/caisse/views.py
from apps.core.mixins import ManagerRequiredMixin

class CaisseListView(ManagerRequiredMixin, ListView):
    template_name = 'caisse/list.html'
    model = Transaction
```

## 📝 Exemples par Application

### Apps/Lavage Auto

```python
# urls.py
from django.urls import path
from . import views

app_name = 'lavage_auto'

urlpatterns = [
    path('', views.LavageAutoListView.as_view(), name='list'),
    path('<int:pk>/', views.LavageAutoDetailView.as_view(), name='detail'),
    path('nouveau/', views.LavageAutoCreateView.as_view(), name='create'),
]

# views.py
from apps.core.permission_mixins import LavageAutoPermissionMixin, CreateCommandeRequiredMixin

class LavageAutoListView(LavageAutoPermissionMixin, ListView):
    template_name = 'lavage_auto/list.html'
    model = CommandeAuto
    paginate_by = 20

class LavageAutoDetailView(LavageAutoPermissionMixin, DetailView):
    template_name = 'lavage_auto/detail.html'
    model = CommandeAuto

class LavageAutoCreateView(CreateCommandeRequiredMixin, CreateView):
    template_name = 'lavage_auto/create.html'
    model = CommandeAuto
    fields = ['client', 'prestation', 'vehicule', 'plaque']
    success_url = reverse_lazy('lavage_auto:list')
```

### Apps/Caisse

```python
# urls.py
from django.urls import path
from . import views

app_name = 'caisse'

urlpatterns = [
    path('', views.CaisseListView.as_view(), name='list'),
    path('transaction/<int:pk>/', views.TransactionDetailView.as_view(), name='detail'),
]

# views.py
from apps.core.permission_mixins import CaissePermissionMixin, ManageTransactionsRequiredMixin

class CaisseListView(CaissePermissionMixin, ListView):
    template_name = 'caisse/list.html'
    model = Transaction
    paginate_by = 20

class TransactionDetailView(ManageTransactionsRequiredMixin, DetailView):
    template_name = 'caisse/detail.html'
    model = Transaction
```

### Apps/Rapports

```python
# urls.py
from django.urls import path
from . import views

app_name = 'rapports'

urlpatterns = [
    path('', views.RapportListView.as_view(), name='list'),
    path('ventes/', views.VentesRapportView.as_view(), name='ventes'),
]

# views.py
from apps.core.permission_mixins import RapportsPermissionMixin, ViewReportsRequiredMixin

class RapportListView(RapportsPermissionMixin, TemplateView):
    template_name = 'rapports/index.html'

class VentesRapportView(ViewReportsRequiredMixin, TemplateView):
    template_name = 'rapports/ventes.html'
```

## 🔧 Configuration des URLs principales

Dans `config/urls.py` :

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),  # Pour login, dashboard, etc.
    path('lavage-auto/', include('apps.lavage_auto.urls')),
    path('lavage-meuble/', include('apps.lavage_meuble.urls')),
    path('caisse/', include('apps.caisse.urls')),
    path('rapports/', include('apps.rapports.urls')),
    path('clients/', include('apps.clients.urls')),
    path('employes/', include('apps.employes.urls')),
    path('tarifs/', include('apps.tarifs.urls')),
]
```

## 🛠️ Middleware pour la sécurité automatique

Dans `config/settings/base.py` :

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    # Ajouter les middlewares de permissions
    'apps.core.middleware.PermissionMiddleware',
    'apps.core.middleware.SecurityHeadersMiddleware',
    'apps.core.middleware.SessionTimeoutMiddleware',
]
```

## 🎨 Personnalisation des messages d'erreur

Les messages sont définis dans chaque mixin et peuvent être personnalisés :

```python
# Dans apps/core/permission_mixins.py
class CaisseRequiredMixin(UserPassesTestMixin):
    def handle_no_permission(self):
        messages.error(self.request, "Vous devez être manager ou plus pour accéder à la caisse.")
        return redirect('core:access_denied')
```

## 📊 Audit et Journalisation

Toutes les tentatives d'accès sont automatiquement journalisées :

```python
# Le middleware journalise automatiquement
JournalActionService.log_action(
    utilisateur=request.user,
    action=f"ACCÈS: {view_class_name}",
    module=module_name,
    reference="",
    detail=f"Accès à {request.get_full_path()}"
)
```

## 🔍 Vérification des permissions en temps réel

Vous pouvez vérifier les permissions n'importe où :

```python
from apps.core.services import PermissionService

# Dans une vue
def ma_vue(request):
    if PermissionService.can_access_module(request.user, 'caisse'):
        # Autorisé
        pass
    else:
        # Non autorisé
        pass

# Dans un template
{% if request.user|has_permission:'manage_transactions' %}
    <!-- Afficher le bouton -->
{% endif %}
```

## 🚀 Bonnes pratiques

1. **Utiliser les mixins de flux complet** : `DashboardPermissionMixin` au lieu de `DashboardRequiredMixin`
2. **Journaliser les actions sensibles** : Utilisez `JournalActionService.log_action()`
3. **Vérifier les permissions côté serveur** : Ne jamais se fier uniquement au frontend
4. **Utiliser les décorateurs pour les vues simples** : `@caisse_required`
5. **Surcharger `handle_no_permission`** pour des messages personnalisés

## 📞 Support

En cas de problème avec les permissions :

1. Vérifiez le rôle de l'utilisateur dans l'admin
2. Consultez le journal d'actions dans `/core/journal/`
3. Vérifiez que les mixins sont correctement importés
4. Assurez-vous que le middleware est activé dans les settings
