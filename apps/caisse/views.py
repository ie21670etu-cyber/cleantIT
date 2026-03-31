from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import JsonResponse
from datetime import date, timedelta
from .models import TransactionModel, ClotureCaisseModel
from .services import TransactionService, ClotureCaisseService
from apps.core.permission_mixins import CaissePermissionMixin
from apps.clients.models import ClientModel


class CaisseIndexView(CaissePermissionMixin, ListView):
    template_name = 'caisse/index.html'
    context_object_name = 'transactions'
    
    def get_queryset(self):
        return TransactionService.get_transactions_today()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'caisse'
        
        # Statistiques du jour
        context['stats'] = TransactionService.get_stats()
        
        # Totaux par mode de paiement
        context['daily_totals'] = TransactionService.get_daily_totals()
        
        # Transactions en attente
        context['pending_transactions'] = TransactionService.get_pending_transactions()
        
        # Vérifier si la caisse est clôturée
        today = date.today()
        context['is_closed'] = ClotureCaisseService.is_closed(today)
        context['cloture'] = ClotureCaisseService.get_cloture_by_date(today)
        
        return context


class TransactionListView(CaissePermissionMixin, ListView):
    model = TransactionModel
    template_name = 'caisse/transaction_list.html'
    context_object_name = 'transactions'
    paginate_by = 30
    
    def get_queryset(self):
        queryset = TransactionService.get_encashed_transactions()
        
        # Filtrage par mode de paiement
        mode = self.request.GET.get('mode')
        if mode:
            queryset = TransactionService.get_transactions_by_mode(mode)
        
        # Filtrage par période
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        if start_date:
            queryset = queryset.filter(date_heure__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date_heure__date__lte=end_date)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'caisse'
        context['modes'] = TransactionModel.PAIEMENT_CHOICES
        return context


class TransactionCreateView(CaissePermissionMixin, CreateView):
    model = TransactionModel
    template_name = 'caisse/transaction_form.html'
    fields = ['client', 'libelle_service', 'montant', 'mode_paiement', 'type_transaction', 'statut']
    success_url = reverse_lazy('caisse:index')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'caisse'
        context['transaction_type'] = self.request.GET.get('type', 'recette')
        context['clients'] = ClientModel.objects.all()
        return context
    
    def get_initial(self):
        initial = super().get_initial()
        transaction_type = self.request.GET.get('type', 'recette')
        if transaction_type == 'recette':
            initial['type_transaction'] = 'complet'
            initial['statut'] = 'encaisse'
            initial['libelle_service'] = 'Recette caisse'
        else:
            initial['type_transaction'] = 'annulation'
            initial['statut'] = 'en_attente'
            initial['libelle_service'] = 'Dépense caisse'
        return initial
    
    def form_valid(self, form):
        try:
            # Ajouter les données par défaut
            transaction_type = self.request.GET.get('type', 'recette')
            form.instance.reference = f"CAISSE-{date.today().strftime('%Y%m%d')}-{TransactionModel.objects.count() + 1}"
            
            transaction = TransactionService.create_transaction(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Transaction {transaction.reference} enregistrée avec succès!')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)
        
        return redirect(self.success_url)


class ClotureCaisseView(CaissePermissionMixin, DetailView):
    model = ClotureCaisseModel
    template_name = 'caisse/cloture.html'
    context_object_name = 'cloture'
    
    def get_object(self, queryset=None):
        today = date.today()
        return ClotureCaisseService.get_cloture_by_date(today) or None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'caisse'
        context['today'] = date.today()
        
        # Totaux du jour
        context['daily_totals'] = TransactionService.get_daily_totals()
        
        # Transactions en attente
        context['pending_transactions'] = TransactionService.get_pending_transactions()
        
        return context
    
    def post(self, request, *args, **kwargs):
        today = date.today()
        
        try:
            cloture, created = ClotureCaisseService.cloturer_caisse(today, request.user)
            
            if created:
                messages.success(request, f'Caisse du {today} clôturée avec succès!')
            else:
                messages.info(request, f'Caisse du {today} déjà clôturée.')
                
            return redirect('caisse:cloture_detail', date=today.strftime('%Y-%m-%d'))
            
        except Exception as e:
            messages.error(request, f'Erreur lors de la clôture: {str(e)}')
        
        return redirect('caisse:index')


class ClotureDetailView(CaissePermissionMixin, DetailView):
    model = ClotureCaisseModel
    template_name = 'caisse/cloture_detail.html'
    context_object_name = 'cloture'
    
    def get_object(self, queryset=None):
        date_str = self.kwargs.get('date')
        try:
            target_date = date.fromisoformat(date_str)
            return ClotureCaisseService.get_cloture_by_date(target_date)
        except:
            return None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'caisse'
        
        if self.object:
            # Transactions du jour
            context['transactions'] = TransactionService.get_transactions_today().filter(
                statut='encaisse'
            )
        
        return context
