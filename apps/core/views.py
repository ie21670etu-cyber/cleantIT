from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from django.http import JsonResponse
from django.core.paginator import Paginator
from apps.lavage_auto.services import CommandeAutoService
from apps.lavage_meuble.services import CommandeDomicileService, CommandeMagasinService
from apps.tarifs.services import PrestationAutoService, TarifMeubleService, TypeMeubleService, PrestationMeubleService
from .models import UserProfile, JournalActionModel, PermissionModel, UserSessionModel
from .services import PermissionService, UserProfileService, JournalActionService, UserSessionService, SecurityService
from .mixins import AdminRequiredMixin, ManagerRequiredMixin, SuperUserRequiredMixin
from .decorators import admin_required, manager_required


class AccessDeniedView(TemplateView):
    """Vue pour la page d'accès refusé"""
    template_name = 'core/access_denied.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'access_denied'
        return context


class DashboardView(LoginRequiredMixin, TemplateView):
    """Vue du tableau de bord avec permissions"""
    template_name = 'dashboard/index.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Vérifier les permissions du dashboard
        if not PermissionService.check_role(request.user, ['super_admin', 'admin', 'manager']):
            messages.error(request, "Vous devez être manager ou plus pour accéder au tableau de bord.")
            return redirect('core:access_denied')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'dashboard'
        
        # Statistiques globales
        try:
            from apps.rapports.services import RapportService
            global_stats = RapportService.get_global_stats()
            context.update(global_stats)
        except:
            # Statistiques par défaut si erreur
            context.update({
                'commandes_aujourdhui': 0,
                'chiffre_affaires_jour': 0,
                'employes_presents': [],
                'alertes_magasin': 0
            })
        
        # Commandes récentes
        try:
            commandes_auto = CommandeAutoService.get_commandes_today()
            commandes_recentes = list(commandes_auto)
            # Trier par date
            commandes_recentes.sort(key=lambda x: x.created_at, reverse=True)
            # Limiter à 5
            context['commandes_recentes'] = commandes_recentes[:5]
        except:
            context['commandes_recentes'] = []
        
        # Employés présents
        try:
            context['employes_presents'] = UserProfileService.get_active_users()[:5]
        except:
            context['employes_presents'] = []
        
        # Transactions récentes
        try:
            from apps.caisse.services import TransactionService
            context['transactions_recentes'] = TransactionService.get_transactions_today()[:5]
        except:
            context['transactions_recentes'] = []
        
        # Alertes magasin (statiques pour l'instant)
        context['alertes_magasin'] = 2
        
        return context


class NouvelleCommandeView(LoginRequiredMixin, TemplateView):
    template_name = 'core/nouvelle_commande.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'commandes'
        
        # Données pour les formulaires
        context['prestations_auto'] = PrestationAutoService.get_all_prestations()
        context['types_meuble'] = TypeMeubleService.get_all_types()
        context['prestations_meuble'] = PrestationMeubleService.get_all_prestations()
        
        # Matrice des tarifs
        tarif_matrix, prestations = TarifMeubleService.get_tarif_matrix()
        context['tarif_matrix'] = tarif_matrix
        context['prestations_matrix'] = prestations
        
        return context
    
    def post(self, request, *args, **kwargs):
        type_commande = request.POST.get('type_commande')
        
        try:
            if type_commande == 'auto':
                data = {
                    'telephone': request.POST.get('telephone'),
                    'nom': request.POST.get('nom'),
                    'prestation': request.POST.get('prestation_id'),
                    'vehicule': request.POST.get('vehicule'),
                    'plaque': request.POST.get('plaque'),
                    'date_heure': request.POST.get('date_heure'),
                    'mode_paiement': request.POST.get('mode_paiement'),
                    'notes': request.POST.get('notes'),
                }
                commande = CommandeAutoService.creer_commande(data, request.user)
                messages.success(request, f'Commande {commande.reference} créée avec succès!')
                return redirect('lavage_auto:detail', pk=commande.id)
                
            elif type_commande == 'domicile':
                data = {
                    'telephone': request.POST.get('telephone'),
                    'nom': request.POST.get('nom'),
                    'adresse': request.POST.get('adresse'),
                    'date_heure': request.POST.get('date_heure'),
                    'mode_paiement': request.POST.get('mode_paiement'),
                    'notes': request.POST.get('notes'),
                }
                
                # Articles
                articles_data = []
                articles_count = int(request.POST.get('articles_count', 1))
                for i in range(articles_count):
                    if request.POST.get(f'type_meuble_{i}') and request.POST.get(f'prestation_{i}'):
                        articles_data.append({
                            'type_meuble_id': request.POST.get(f'type_meuble_{i}'),
                            'prestation_id': request.POST.get(f'prestation_{i}'),
                            'longueur': float(request.POST.get(f'longueur_{i}')),
                            'largeur': float(request.POST.get(f'largeur_{i}')),
                        })
                
                commande = CommandeDomicileService.creer_commande(data, articles_data, request.user)
                messages.success(request, f'Commande {commande.reference} créée avec succès!')
                return redirect('lavage_meuble:dom_detail', pk=commande.id)
                
            elif type_commande == 'magasin':
                data = {
                    'telephone': request.POST.get('telephone'),
                    'nom': request.POST.get('nom'),
                    'date_depot': request.POST.get('date_depot'),
                    'date_prevue': request.POST.get('date_prevue'),
                    'mode_paiement': request.POST.get('mode_paiement'),
                    'notes': request.POST.get('notes'),
                    'avance': float(request.POST.get('avance', 0)),
                }
                
                # Articles
                articles_data = []
                articles_count = int(request.POST.get('articles_count', 1))
                for i in range(articles_count):
                    if request.POST.get(f'type_meuble_{i}') and request.POST.get(f'prestation_{i}'):
                        articles_data.append({
                            'type_meuble_id': request.POST.get(f'type_meuble_{i}'),
                            'prestation_id': request.POST.get(f'prestation_{i}'),
                            'longueur': float(request.POST.get(f'longueur_{i}')),
                            'largeur': float(request.POST.get(f'largeur_{i}')),
                        })
                
                commande = CommandeMagasinService.creer_commande(data, articles_data, request.user)
                messages.success(request, f'Dépôt {commande.reference} créé avec succès!')
                return redirect('lavage_meuble:mag_detail', pk=commande.id)
                
        except Exception as e:
            messages.error(request, f'Erreur lors de la création: {str(e)}')
        
        return redirect('commandes:nouvelle_commande')


# Vues de gestion des utilisateurs
class UserListView(AdminRequiredMixin, ListView):
    """Liste des utilisateurs"""
    model = User
    template_name = 'core/users/list.html'
    context_object_name = 'users'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = User.objects.select_related('userprofile').order_by('-date_joined')
        
        # Filtrage par rôle
        role_filter = self.request.GET.get('role')
        if role_filter:
            queryset = queryset.filter(userprofile__role=role_filter)
        
        # Filtrage par statut
        status_filter = self.request.GET.get('status')
        if status_filter == 'active':
            queryset = queryset.filter(is_active=True, userprofile__actif=True)
        elif status_filter == 'inactive':
            queryset = queryset.filter(is_active=False)
        
        # Recherche
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(username__icontains=search) |
                models.Q(first_name__icontains=search) |
                models.Q(last_name__icontains=search) |
                models.Q(email__icontains=search) |
                models.Q(userprofile__telephone__icontains=search)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'users'
        context['user_stats'] = UserProfileService.get_user_stats()
        context['roles'] = UserProfile.ROLE_CHOICES
        return context


class UserDetailView(AdminRequiredMixin, DetailView):
    """Détail d'un utilisateur"""
    model = User
    template_name = 'core/users/detail.html'
    context_object_name = 'user_obj'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'users'
        context['user_actions'] = JournalActionService.get_user_actions(self.object, limit=20)
        context['user_sessions'] = UserSessionService.get_active_sessions(self.object)
        context['user_permissions'] = PermissionService.get_user_permissions(self.object)
        return context


class UserCreateView(AdminRequiredMixin, CreateView):
    """Création d'un utilisateur"""
    model = User
    template_name = 'core/users/form.html'
    fields = ['username', 'first_name', 'last_name', 'email', 'password']
    success_url = reverse_lazy('core:users_list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        # Créer le profil utilisateur
        UserProfileService.create_user_profile(
            user=self.object,
            role=self.request.POST.get('role', 'receptionniste'),
            department=self.request.POST.get('department'),
            telephone=self.request.POST.get('telephone'),
            agence_id=self.request.POST.get('agence')
        )
        
        messages.success(self.request, f'Utilisateur {self.object.username} créé avec succès!')
        return response


class UserUpdateView(AdminRequiredMixin, UpdateView):
    """Modification d'un utilisateur"""
    model = User
    template_name = 'core/users/form.html'
    fields = ['username', 'first_name', 'last_name', 'email', 'is_active']
    success_url = reverse_lazy('core:users_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'users'
        context['user_profile'] = self.object.userprofile
        return context
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Mettre à jour le profil
        UserProfileService.update_user_profile(
            user=self.object,
            role=self.request.POST.get('role'),
            department=self.request.POST.get('department'),
            telephone=self.request.POST.get('telephone'),
            agence_id=self.request.POST.get('agence'),
            actif=self.request.POST.get('actif', 'on') == 'on'
        )
        
        messages.success(self.request, f'Utilisateur {self.object.username} mis à jour avec succès!')
        return response


# Vues de gestion des permissions
class PermissionListView(AdminRequiredMixin, ListView):
    """Liste des permissions"""
    model = PermissionModel
    template_name = 'core/permissions/list.html'
    context_object_name = 'permissions'
    paginate_by = 20
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'permissions'
        return context


class PermissionCreateView(AdminRequiredMixin, CreateView):
    """Création d'une permission"""
    model = PermissionModel
    template_name = 'core/permissions/form.html'
    fields = ['nom', 'code', 'description', 'roles_autorises', 'actif']
    success_url = reverse_lazy('core:permissions_list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Permission {form.instance.nom} créée avec succès!')
        return response


# Vues de gestion des sessions
class SessionListView(AdminRequiredMixin, ListView):
    """Liste des sessions actives"""
    model = UserSessionModel
    template_name = 'core/sessions/list.html'
    context_object_name = 'sessions'
    paginate_by = 30
    
    def get_queryset(self):
        return UserSessionService.get_active_sessions().order_by('-date_debut')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'sessions'
        context['session_count'] = UserSessionService.get_session_count()
        return context


# Vues de journal d'actions
class JournalListView(ManagerRequiredMixin, ListView):
    """Liste du journal d'actions"""
    model = JournalActionModel
    template_name = 'core/journal/list.html'
    context_object_name = 'actions'
    paginate_by = 30
    
    def get_queryset(self):
        queryset = JournalActionModel.objects.select_related('utilisateur').order_by('-date_heure')
        
        # Filtrage par module
        module_filter = self.request.GET.get('module')
        if module_filter:
            queryset = queryset.filter(module=module_filter)
        
        # Filtrage par utilisateur
        user_filter = self.request.GET.get('user')
        if user_filter:
            queryset = queryset.filter(utilisateur_id=user_filter)
        
        # Recherche
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(action__icontains=search) |
                models.Q(detail__icontains=search) |
                models.Q(reference__icontains=search)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'journal'
        context['modules'] = JournalActionModel.objects.values('module').distinct()
        context['users'] = User.objects.all()
        return context


# Vues API pour AJAX
class UserPermissionsAPIView(LoginRequiredMixin, View):
    """API pour récupérer les permissions de l'utilisateur connecté"""
    
    def get(self, request):
        permissions = PermissionService.get_user_permissions(request.user)
        modules = PermissionService.get_accessible_modules(request.user)
        
        return JsonResponse({
            'permissions': permissions,
            'modules': modules,
            'role': getattr(request.user.userprofile, 'role', 'unknown')
        })


class UserSessionAPIView(LoginRequiredMixin, View):
    """API pour gérer les sessions utilisateur"""
    
    def post(self, request):
        """Déconnecte toutes les sessions sauf la actuelle"""
        UserSessionService.deactivate_user_sessions(request.user)
        messages.success(request, 'Toutes vos autres sessions ont été déconnectées.')
        return JsonResponse({'success': True})
    
    def delete(self, request, session_key):
        """Déconnecte une session spécifique"""
        UserSessionService.deactivate_session(session_key)
        return JsonResponse({'success': True})
