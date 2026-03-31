from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from .models import PrestationAutoModel, TypeMeubleModel, PrestationMeubleModel, TarifMeubleModel
from .services import (
    PrestationAutoService, TypeMeubleService, 
    PrestationMeubleService, TarifMeubleService
)
from apps.core.permission_mixins import TarifsPermissionMixin


class TarifListView(TarifsPermissionMixin, ListView):
    model = TarifMeubleModel
    template_name = 'tarifs/list.html'
    context_object_name = 'tarifs'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'tarifs'
        
        # Données pour les sections
        context['prestations_auto'] = PrestationAutoService.get_all_prestations()
        context['tarifs_meuble'] = TarifMeubleService.get_all_tarifs()
        
        # Matrice des tarifs
        tarif_matrix, prestations = TarifMeubleService.get_tarif_matrix()
        context['tarif_matrix'] = tarif_matrix
        context['prestations_matrix'] = prestations
        
        return context


# Prestations Auto
class PrestationAutoListView(TarifsPermissionMixin, ListView):
    model = PrestationAutoModel
    template_name = 'tarifs/auto_list.html'
    context_object_name = 'prestations'
    
    def get_queryset(self):
        return PrestationAutoService.get_all_prestations()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'tarifs'
        context['section'] = 'auto'
        return context


class PrestationAutoCreateView(TarifsPermissionMixin, CreateView):
    model = PrestationAutoModel
    template_name = 'tarifs/auto_create.html'
    fields = ['nom', 'prix', 'duree_min']
    success_url = reverse_lazy('tarifs:auto_list')
    
    def form_valid(self, form):
        try:
            prestation = PrestationAutoService.create_prestation(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Prestation {prestation.nom} créée avec succès!')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)
        
        return redirect(self.success_url)


class PrestationAutoUpdateView(TarifsPermissionMixin, UpdateView):
    model = PrestationAutoModel
    template_name = 'tarifs/auto_update.html'
    fields = ['nom', 'prix', 'duree_min']
    
    def form_valid(self, form):
        try:
            prestation = PrestationAutoService.update_prestation(self.object.id, form.cleaned_data, self.request.user)
            messages.success(self.request, f'Prestation {prestation.nom} mise à jour avec succès!')
            return redirect('tarifs:auto_list')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class PrestationAutoDeleteView(TarifsPermissionMixin, DeleteView):
    model = PrestationAutoModel
    template_name = 'tarifs/auto_delete.html'
    success_url = reverse_lazy('tarifs:auto_list')
    
    def delete(self, request, *args, **kwargs):
        try:
            PrestationAutoService.delete_prestation(self.object.id, request.user)
            messages.success(request, f'Prestation {self.object.nom} supprimée avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect(self.success_url)


# Tarifs Meublé
class TarifMeubleListView(TarifsPermissionMixin, ListView):
    model = TarifMeubleModel
    template_name = 'tarifs/meuble_list.html'
    context_object_name = 'tarifs'
    
    def get_queryset(self):
        return TarifMeubleService.get_all_tarifs()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'tarifs'
        context['section'] = 'meuble'
        return context


class TarifMeubleCreateView(TarifsPermissionMixin, CreateView):
    model = TarifMeubleModel
    template_name = 'tarifs/meuble_create.html'
    fields = ['type_meuble', 'prestation', 'prix_m2']
    success_url = reverse_lazy('tarifs:meuble_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'tarifs'
        context['section'] = 'meuble'
        context['types_meuble'] = TypeMeubleService.get_all_types()
        context['prestations_meuble'] = PrestationMeubleService.get_all_prestations()
        return context
    
    def form_valid(self, form):
        try:
            tarif = TarifMeubleService.create_tarif(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Tarif créé avec succès!')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)
        
        return redirect(self.success_url)


class TarifMeubleUpdateView(TarifsPermissionMixin, UpdateView):
    model = TarifMeubleModel
    template_name = 'tarifs/meuble_update.html'
    fields = ['prix_m2']
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'tarifs'
        context['section'] = 'meuble'
        return context
    
    def form_valid(self, form):
        try:
            tarif = TarifMeubleService.update_tarif(self.object.id, form.cleaned_data, self.request.user)
            messages.success(self.request, f'Tarif mis à jour avec succès!')
            return redirect('tarifs:meuble_list')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class TarifMeubleDeleteView(TarifsPermissionMixin, DeleteView):
    model = TarifMeubleModel
    template_name = 'tarifs/meuble_delete.html'
    success_url = reverse_lazy('tarifs:meuble_list')
    
    def delete(self, request, *args, **kwargs):
        try:
            TarifMeubleService.delete_tarif(self.object.id, request.user)
            messages.success(request, f'Tarif supprimé avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect(self.success_url)
