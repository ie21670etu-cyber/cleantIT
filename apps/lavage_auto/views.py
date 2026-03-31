from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from .models import CommandeAutoModel
from .services import CommandeAutoService
from .forms import CommandeAutoCreateForm
from apps.tarifs.services import PrestationAutoService
from apps.core.permission_mixins import LavageAutoPermissionMixin, CreateCommandeRequiredMixin


class LavageAutoListView(LavageAutoPermissionMixin, ListView):
    model = CommandeAutoModel
    template_name = 'lavage_auto/list.html'
    context_object_name = 'commandes'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = CommandeAutoService.get_commandes_today()
        
        # Filtrage par statut
        statut = self.request.GET.get('statut')
        if statut:
            queryset = queryset.filter(statut=statut)
        
        # Recherche
        search = self.request.GET.get('search')
        if search:
            queryset = CommandeAutoService.search_commandes(search)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_auto'
        context['stats'] = CommandeAutoService.get_stats()
        context['statuts'] = CommandeAutoModel.STATUT_CHOICES
        return context


class LavageAutoDetailView(LavageAutoPermissionMixin, DetailView):
    model = CommandeAutoModel
    template_name = 'lavage_auto/detail.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_auto'
        return context


class LavageAutoCreateView(CreateCommandeRequiredMixin, CreateView):
    model = CommandeAutoModel
    template_name = 'lavage_auto/create.html'
    form_class = CommandeAutoCreateForm
    
    def get_form_kwargs(self):
        """Retourne les kwargs pour le formulaire sans 'instance'"""
        kwargs = super().get_form_kwargs()
        # Supprimer 'instance' car CommandeAutoCreateForm n'hérite pas de ModelForm
        kwargs.pop('instance', None)
        return kwargs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_auto'
        context['prestations'] = PrestationAutoService.get_all_prestations()
        return context
    
    def form_valid(self, form):
        try:
            commande = CommandeAutoService.creer_commande(form.cleaned_data, self.request.user)
            messages.success(self.request, f'Commande {commande.reference} créée avec succès!')
            return redirect('lavage_auto:detail', pk=commande.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class LavageAutoStatutView(LavageAutoPermissionMixin, DetailView):
    model = CommandeAutoModel
    template_name = 'lavage_auto/detail.html'
    context_object_name = 'commande'
    
    def post(self, request, *args, **kwargs):
        commande = self.get_object()
        
        try:
            updated_commande = CommandeAutoService.changer_statut(commande.id, request.user)
            messages.success(request, f'Statut changé: {updated_commande.get_statut_display()}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect('lavage_auto:detail', pk=commande.id)


class LavageAutoRecuView(LavageAutoPermissionMixin, DetailView):
    model = CommandeAutoModel
    template_name = 'lavage_auto/recu.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_auto'
        
        # Générer les données du reçu
        recu_data = CommandeAutoService.generer_recu(self.object.id)
        context['recu'] = recu_data
        
        return context
    
    def get(self, request, *args, **kwargs):
        commande = self.get_object()
        
        if commande.statut != 'termine':
            messages.error(request, 'Le reçu n\'est disponible que pour les commandes terminées.')
            return redirect('lavage_auto:detail', pk=commande.id)
        
        # Si format PDF demandé
        if request.GET.get('format') == 'pdf':
            return self.generate_pdf(commande)
        
        return super().get(request, *args, **kwargs)
    
    def generate_pdf(self, commande):
        """Génère un PDF du reçu"""
        recu_data = CommandeAutoService.generer_recu(commande.id)
        
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # En-tête
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 50, "REÇU DE PAIEMENT")
        
        # Informations
        p.setFont("Helvetica", 12)
        y_position = height - 100
        
        p.drawString(50, y_position, f"Référence: {recu_data['reference']}")
        y_position -= 20
        p.drawString(50, y_position, f"Date: {recu_data['date'].strftime('%d/%m/%Y %H:%M')}")
        y_position -= 30
        
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Client:")
        p.setFont("Helvetica", 12)
        y_position -= 20
        p.drawString(50, y_position, f"Nom: {recu_data['client']['nom']}")
        y_position -= 15
        p.drawString(50, y_position, f"Téléphone: {recu_data['client']['telephone']}")
        y_position -= 30
        
        # Service
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Service:")
        p.setFont("Helvetica", 12)
        y_position -= 20
        p.drawString(50, y_position, f"{recu_data['service']['libelle']}")
        y_position -= 15
        p.drawString(50, y_position, f"Durée: {recu_data['service']['duree']}")
        y_position -= 15
        p.drawString(50, y_position, f"Véhicule: {recu_data['vehicule']['marque']} ({recu_data['vehicule']['plaque']})")
        y_position -= 30
        
        # Montant
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y_position, f"Total: {recu_data['paiement']['montant']:.2f} MRU")
        y_position -= 20
        p.setFont("Helvetica", 10)
        p.drawString(50, y_position, f"Mode de paiement: {recu_data['paiement']['mode']}")
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf')
