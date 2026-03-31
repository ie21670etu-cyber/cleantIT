from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from apps.rapports.services import RapportService
from apps.lavage_auto.services import CommandeAutoService
from apps.lavage_meuble.services import CommandeDomicileService, CommandeMagasinService
from apps.employes.services import PointageService
from apps.caisse.services import TransactionService


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'dashboard'
        
        # Statistiques globales
        try:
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
            context['employes_presents'] = PointageService.get_pointages_today()
        except:
            context['employes_presents'] = []
        
        # Transactions récentes
        try:
            context['transactions_recentes'] = TransactionService.get_transactions_today()
        except:
            context['transactions_recentes'] = []
        
        # Alertes magasin (statiques pour l'instant)
        context['alertes_magasin'] = 2
        
        return context
