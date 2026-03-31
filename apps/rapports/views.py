from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import HttpResponse
import csv
from datetime import date, timedelta
from .models import ObjectifModel
from .services import RapportService, ObjectifService
from apps.core.permission_mixins import RapportsPermissionMixin


class RapportIndexView(RapportsPermissionMixin, ListView):
    template_name = 'rapports/index.html'
    context_object_name = 'stats'
    
    def get_queryset(self):
        return None  # Pas de queryset, on utilise get_context_data
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'rapports'
        
        # Statistiques globales
        context['global_stats'] = RapportService.get_global_stats()
        
        # Progression des objectifs
        context['objectif_progression'] = RapportService.get_objectifs_progression()
        
        return context


class RapportVentesView(RapportsPermissionMixin, ListView):
    template_name = 'rapports/ventes.html'
    context_object_name = 'stats'
    
    def get_queryset(self):
        return None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'rapports'
        context['section'] = 'ventes'
        
        # Période par défaut (7 derniers jours)
        end_date = date.today()
        start_date = end_date - timedelta(days=7)
        
        # Paramètres de filtrage
        if self.request.GET.get('start_date'):
            start_date = date.fromisoformat(self.request.GET.get('start_date'))
        if self.request.GET.get('end_date'):
            end_date = date.fromisoformat(self.request.GET.get('end_date'))
        
        context['start_date'] = start_date
        context['end_date'] = end_date
        context['stats'] = RapportService.get_ventes_stats(start_date, end_date)
        
        return context


class RapportClientsView(RapportsPermissionMixin, ListView):
    template_name = 'rapports/clients.html'
    context_object_name = 'stats'
    
    def get_queryset(self):
        return None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'rapports'
        context['section'] = 'clients'
        
        # Statistiques clients
        context['stats'] = RapportService.get_clients_stats()
        
        return context


class RapportEmployesView(RapportsPermissionMixin, ListView):
    template_name = 'rapports/employes.html'
    context_object_name = 'stats'
    
    def get_queryset(self):
        return None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'rapports'
        context['section'] = 'employes'
        
        # Statistiques employés
        context['stats'] = RapportService.get_employes_stats()
        
        return context


class RapportCaisseView(RapportsPermissionMixin, ListView):
    template_name = 'rapports/caisse.html'
    context_object_name = 'stats'
    
    def get_queryset(self):
        return None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'rapports'
        context['section'] = 'caisse'
        
        # Mois et année par défaut
        today = date.today()
        year = int(self.request.GET.get('year', today.year))
        month = int(self.request.GET.get('month', today.month))
        
        context['year'] = year
        context['month'] = month
        context['stats'] = RapportService.get_caisse_stats(year, month)
        
        return context


class ExportCSVView(RapportsPermissionMixin, DetailView):
    def get(self, request, *args, **kwargs):
        report_type = request.GET.get('type', 'ventes')
        export_format = request.GET.get('format', 'csv')
        date_debut = request.GET.get('debut')
        date_fin = request.GET.get('fin')
        
        if export_format == 'pdf':
            return self._export_pdf(report_type, date_debut, date_fin)
        elif export_format == 'excel':
            return self._export_excel(report_type, date_debut, date_fin)
        else:
            return self._export_csv(report_type, date_debut, date_fin)
    
    def _export_csv(self, report_type, date_debut, date_fin):
        # Créer la réponse CSV
        response = HttpResponse(content_type='text/csv')
        filename = f'rapport_{report_type}_{date.today()}.csv'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        writer = csv.writer(response)
        
        # En-tête avec période
        writer.writerow([f'Rapport {report_type.upper()}'])
        if date_debut and date_fin:
            writer.writerow([f'Période: {date_debut} au {date_fin}'])
        writer.writerow([])
        
        if report_type == 'ventes':
            self._export_ventes_csv(writer)
        elif report_type == 'clients':
            self._export_clients_csv(writer)
        elif report_type == 'employes':
            self._export_employes_csv(writer)
        elif report_type == 'caisse':
            self._export_caisse_csv(writer)
        else:
            self._export_global_csv(writer)
        
        return response
    
    def _export_pdf(self, report_type, date_debut, date_fin):
        # Simulation d'export PDF
        response = HttpResponse(content_type='application/pdf')
        filename = f'rapport_{report_type}_{date.today()}.pdf'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Pour l'instant, on retourne un message
        response.write(b'%PDF-1.4\n% Export PDF simulation')
        return response
    
    def _export_excel(self, report_type, date_debut, date_fin):
        # Simulation d'export Excel
        response = HttpResponse(content_type='application/vnd.ms-excel')
        filename = f'rapport_{report_type}_{date.today()}.xls'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Pour l'instant, on retourne un CSV simple qui peut être ouvert par Excel
        return self._export_csv(report_type, date_debut, date_fin)
    
    def _export_ventes_csv(self, writer):
        # En-tête
        writer.writerow(['Type', 'Référence', 'Date', 'Client', 'Montant', 'Statut'])
        
        # Données ventes auto
        from apps.lavage_auto.services import CommandeAutoService
        commandes_auto = CommandeAutoService.get_commandes_today()
        for cmd in commandes_auto:
            writer.writerow([
                'Auto', cmd.reference, cmd.date_heure.strftime('%Y-%m-%d %H:%M'),
                cmd.client.nom, cmd.montant, cmd.get_statut_display()
            ])
    
    def _export_clients_csv(self, writer):
        writer.writerow(['Nom', 'Téléphone', 'Adresse', 'Nb Commandes', 'Total Dépensé', 'Niveau Fidélité'])
        
        from apps.clients.services import ClientService
        clients = ClientService.get_all()
        for client in clients:
            writer.writerow([
                client.nom, client.telephone, client.adresse,
                client.nb_commandes, client.total_depense, client.niveau_fidelite
            ])
    
    def _export_employes_csv(self, writer):
        writer.writerow(['Nom', 'Rôle', 'Téléphone', 'Salaire', 'Date Embauche', 'Actif'])
        
        from apps.employes.services import EmployeService
        employes = EmployeService.get_all()
        for emp in employes:
            writer.writerow([
                emp.nom_complet, emp.get_role_display(), emp.telephone,
                emp.salaire, emp.date_embauche, 'Oui' if emp.actif else 'Non'
            ])
    
    def _export_caisse_csv(self, writer):
        writer.writerow(['Référence', 'Date', 'Client', 'Libellé', 'Montant', 'Mode Paiement', 'Statut'])
        
        from apps.caisse.services import TransactionService
        transactions = TransactionService.get_encashed_transactions()
        for trans in transactions:
            writer.writerow([
                trans.reference, trans.date_heure.strftime('%Y-%m-%d %H:%M'),
                trans.client.nom if trans.client else '',
                trans.libelle_service, trans.montant,
                trans.get_mode_paiement_display(), trans.get_statut_display()
            ])


class ObjectifListView(LoginRequiredMixin, ListView):
    model = ObjectifModel
    template_name = 'rapports/objectif_list.html'
    context_object_name = 'objectifs'
    
    def get_queryset(self):
        year = int(self.request.GET.get('year', date.today().year))
        return ObjectifService.get_year_objectifs(year)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'rapports'
        context['section'] = 'objectifs'
        
        # Année sélectionnée
        context['year'] = int(self.request.GET.get('year', date.today().year))
        
        return context


class ObjectifCreateView(LoginRequiredMixin, CreateView):
    model = ObjectifModel
    template_name = 'rapports/objectif_create.html'
    fields = ['mois', 'annee', 'objectif_auto', 'objectif_domicile', 'objectif_magasin']
    success_url = reverse_lazy('rapports:objectif_list')
    
    def form_valid(self, form):
        try:
            objectif = ObjectifService.create_objectif(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Objectif {objectif.mois}/{objectif.annee} créé avec succès!')
            return redirect('rapports:objectif_list')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class ObjectifUpdateView(LoginRequiredMixin, UpdateView):
    model = ObjectifModel
    template_name = 'rapports/objectif_update.html'
    fields = ['objectif_auto', 'objectif_domicile', 'objectif_magasin']
    
    def form_valid(self, form):
        try:
            objectif = ObjectifService.update_objectif(self.object.id, form.cleaned_data, self.request.user)
            messages.success(self.request, f'Objectif {objectif.mois}/{objectif.annee} mis à jour avec succès!')
            return redirect('rapports:objectif_list')
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)
