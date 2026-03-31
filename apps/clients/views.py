from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from .models import ClientModel
from .services import ClientService
from apps.core.permission_mixins import ClientsPermissionMixin, CreateCommandeRequiredMixin


class ClientListView(ClientsPermissionMixin, ListView):
    model = ClientModel
    template_name = 'clients/list.html'
    context_object_name = 'clients'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = ClientService.get_all()
        
        # Recherche
        search = self.request.GET.get('search')
        if search:
            queryset = ClientService.search_clients(search)
        
        # Filtrage par fidélité
        fidelite = self.request.GET.get('fidelite')
        if fidelite == 'vip':
            queryset = [client for client in queryset if client.niveau_fidelite == 'VIP']
        elif fidelite == 'regulier':
            queryset = [client for client in queryset if client.niveau_fidelite == 'Régulier']
        elif fidelite == 'nouveau':
            queryset = [client for client in queryset if client.niveau_fidelite == 'Nouveau']
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'clients'
        context['stats'] = ClientService.get_client_stats()
        return context


class ClientDetailView(ClientsPermissionMixin, DetailView):
    model = ClientModel
    template_name = 'clients/detail.html'
    context_object_name = 'client'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'clients'
        
        # Historique des commandes
        context['commandes_history'] = ClientService.get_client_commandes_history(self.object)
        
        # Statistiques du client
        context['total_depense'] = ClientService.get_client_total_spent(self.object)
        context['niveau_fidelite'] = ClientService.get_client_fidelity(self.object)
        
        return context


class ClientCreateView(ClientsPermissionMixin, CreateView):
    model = ClientModel
    template_name = 'clients/form.html'
    fields = ['nom', 'telephone', 'adresse']
    success_url = reverse_lazy('clients:list')
    
    def form_valid(self, form):
        try:
            client = ClientService.create_client(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Client {client.nom} créé avec succès!')
            return redirect('clients:detail', pk=client.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class ClientUpdateView(ClientsPermissionMixin, UpdateView):
    model = ClientModel
    template_name = 'clients/form.html'
    fields = ['nom', 'telephone', 'adresse']
    
    def form_valid(self, form):
        try:
            client = ClientService.update_client(self.object.id, form.cleaned_data, self.request.user)
            messages.success(self.request, f'Client {client.nom} mis à jour avec succès!')
            return redirect('clients:detail', pk=client.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class ClientDeleteView(ClientsPermissionMixin, DeleteView):
    model = ClientModel
    template_name = 'clients/confirm_delete.html'
    success_url = reverse_lazy('clients:list')
    
    def get_object(self):
        pk = self.kwargs.get('pk')
        return ClientModel.objects.get(id=pk)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'clients'
        return context
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            ClientService.delete_client(self.object.id, request.user)
            messages.success(request, f'Client {self.object.nom} supprimé avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect(self.success_url)
