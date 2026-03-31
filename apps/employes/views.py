from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import JsonResponse
from .models import EmployeModel, PointageModel, CongeModel
from .services import EmployeService, PointageService, CongeService
from datetime import date
from apps.core.permission_mixins import EmployesPermissionMixin


class EmployeListView(EmployesPermissionMixin, ListView):
    model = EmployeModel
    template_name = 'employes/list_simple.html'
    context_object_name = 'employes'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = EmployeService.get_all()
        
        # Recherche
        search = self.request.GET.get('search')
        if search:
            queryset = EmployeService.search_employes(search)
        
        # Filtrage par rôle
        role = self.request.GET.get('role')
        if role:
            queryset = EmployeService.get_employes_by_role(role)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        context['stats'] = EmployeService.get_employe_stats()
        context['roles'] = EmployeModel.ROLE_CHOICES
        return context


class EmployeDetailView(EmployesPermissionMixin, DetailView):
    model = EmployeModel
    template_name = 'employes/detail.html'
    context_object_name = 'employe'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        
        # Pointages récents
        context['pointages_recents'] = PointageService.get_employe_pointages(
            self.object.id, limit=10
        )
        
        # Congés
        context['conges'] = CongeService.get_employe_conges(self.object.id)
        
        return context


class EmployeCreateView(EmployesPermissionMixin, CreateView):
    model = EmployeModel
    template_name = 'employes/create.html'
    fields = ['nom_complet', 'role', 'telephone', 'salaire', 'date_embauche']
    
    def form_valid(self, form):
        try:
            employe = EmployeService.create_employe(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Employé {employe.nom_complet} créé avec succès!')
            return redirect('employes:detail', pk=employe.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class EmployeUpdateView(EmployesPermissionMixin, UpdateView):
    model = EmployeModel
    template_name = 'employes/update.html'
    fields = ['nom_complet', 'role', 'telephone', 'salaire', 'date_embauche']
    
    def form_valid(self, form):
        try:
            employe = EmployeService.update_employe(self.object.id, form.cleaned_data, self.request.user)
            messages.success(self.request, f'Employé {employe.nom_complet} mis à jour avec succès!')
            return redirect('employes:detail', pk=employe.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class EmployeDeleteView(EmployesPermissionMixin, DeleteView):
    model = EmployeModel
    template_name = 'employes/confirm_delete.html'
    success_url = reverse_lazy('employes:list')
    
    def delete(self, request, *args, **kwargs):
        try:
            EmployeService.delete_employe(self.object.id, request.user)
            messages.success(request, f'Employé {self.object.nom_complet} supprimé avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect(self.success_url)


class PointageListView(LoginRequiredMixin, ListView):
    model = PointageModel
    template_name = 'employes/pointage_list.html'
    context_object_name = 'pointages'
    paginate_by = 30
    
    def get_queryset(self):
        queryset = PointageService.get_today_pointages()
        
        # Filtrage par statut
        statut = self.request.GET.get('statut')
        if statut:
            queryset = queryset.filter(statut=statut)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        context['section'] = 'pointage'
        context['stats'] = PointageService.get_daily_stats()
        context['statuts'] = PointageModel.STATUT_CHOICES
        return context


class PointageCreateView(LoginRequiredMixin, CreateView):
    model = PointageModel
    template_name = 'employes/pointage_create.html'
    fields = ['employe', 'statut', 'heure_arrivee', 'heure_depart']
    success_url = reverse_lazy('employes:pointage_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        context['section'] = 'pointage'
        context['employes'] = EmployeService.get_all()
        context['statuts'] = PointageModel.STATUT_CHOICES
        return context
    
    def form_valid(self, form):
        try:
            pointage = PointageService.create_pointage(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Pointage enregistré pour {pointage.employe.nom_complet}!')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)
        
        return redirect(self.success_url)


class CongeListView(LoginRequiredMixin, ListView):
    model = CongeModel
    template_name = 'employes/conge_list.html'
    context_object_name = 'conges'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = CongeService.get_pending_conges()
        
        # Filtrage par statut
        statut = self.request.GET.get('statut')
        if statut:
            if statut == 'en_attente':
                queryset = CongeService.get_pending_conges()
            elif statut == 'approuve':
                queryset = CongeService.get_approved_conges()
            elif statut == 'en_cours':
                queryset = CongeService.get_current_conges()
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        context['section'] = 'conges'
        context['stats'] = CongeService.get_conge_stats()
        context['statuts'] = CongeModel.STATUT_CHOICES
        context['current_conges'] = CongeService.get_current_conges()
        return context


class CongeCreateView(LoginRequiredMixin, CreateView):
    model = CongeModel
    template_name = 'employes/conge_create.html'
    fields = ['employe', 'type_conge', 'date_debut', 'date_fin', 'commentaire']
    success_url = reverse_lazy('employes:conge_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        context['section'] = 'conges'
        context['employes'] = EmployeService.get_all()
        context['types'] = CongeModel.TYPE_CHOICES
        return context
    
    def form_valid(self, form):
        try:
            conge = CongeService.create_conge(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Demande de congé créée pour {conge.employe.nom_complet}!')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)
        
        return redirect(self.success_url)


class CongeApprouverView(LoginRequiredMixin, DetailView):
    model = CongeModel
    template_name = 'employes/conge_detail.html'
    context_object_name = 'conge'
    
    def post(self, request, *args, **kwargs):
        conge = self.get_object()
        action = request.POST.get('action')
        
        try:
            if action == 'approuver':
                CongeService.approve_conge(conge.id, request.user)
                messages.success(request, f'Congé approuvé pour {conge.employe.nom_complet}!')
            elif action == 'refuser':
                CongeService.refuse_conge(conge.id, request.user)
                messages.success(request, f'Congé refusé pour {conge.employe.nom_complet}!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect('employes:conge_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'employes'
        context['section'] = 'conges'
        return context
