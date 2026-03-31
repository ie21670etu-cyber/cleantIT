from django.views.generic import ListView, DetailView, CreateView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from .models import CommandeDomicileModel, CommandeMagasinModel
from .services import CommandeDomicileService, CommandeMagasinService
from .forms import CommandeDomicileCreateForm
from apps.tarifs.services import TypeMeubleService, PrestationMeubleService
from apps.core.permission_mixins import LavageMeublePermissionMixin, CreateCommandeRequiredMixin


class DomicileListView(LavageMeublePermissionMixin, ListView):
    model = CommandeDomicileModel
    template_name = 'lavage_meuble/dom_list.html'
    context_object_name = 'commandes'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = CommandeDomicileService.get_commandes_today()
        
        # Filtrage par statut
        statut = self.request.GET.get('statut')
        if statut:
            queryset = queryset.filter(statut=statut)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'domicile'
        context['statuts'] = CommandeDomicileModel.STATUT_CHOICES
        
        # Calculer les statistiques
        commandes = self.get_queryset()
        context['stats'] = {
            'total': commandes.count(),
            'en_cours': commandes.filter(statut='en_cours').count(),
            'terminees': commandes.filter(statut='termine').count(),
            'chiffre_affaires': sum(c.montant_total for c in commandes.filter(statut='termine'))
        }
        
        return context


class DomicileDetailView(LavageMeublePermissionMixin, DetailView):
    model = CommandeDomicileModel
    template_name = 'lavage_meuble/dom_detail.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'domicile'
        return context


class DomicileCreateView(CreateCommandeRequiredMixin, FormView):
    template_name = 'lavage_meuble/dom_create.html'
    form_class = CommandeDomicileCreateForm
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'domicile'
        context['types_meuble'] = TypeMeubleService.get_all_types()
        context['prestations_meuble'] = PrestationMeubleService.get_all_prestations()
        
        # Ajouter les clients existants
        from apps.clients.services import ClientService
        context['clients'] = ClientService.get_all()
        
        return context
    
    def form_valid(self, form):
        # Récupérer les articles depuis le POST
        articles_data = []
        articles_count = int(self.request.POST.get('articles_count', 1))
        
        for i in range(articles_count):
            if self.request.POST.get(f'type_meuble_{i}') and self.request.POST.get(f'prestation_{i}'):
                articles_data.append({
                    'type_meuble_id': self.request.POST.get(f'type_meuble_{i}'),
                    'prestation_id': self.request.POST.get(f'prestation_{i}'),
                    'longueur': float(self.request.POST.get(f'longueur_{i}')),
                    'largeur': float(self.request.POST.get(f'largeur_{i}')),
                })
        
        if not articles_data:
            messages.error(self.request, 'Veuillez ajouter au moins un article.')
            return self.form_invalid(form)
        
        try:
            # Ajouter les informations client au formulaire
            form_data = form.cleaned_data.copy()
            
            commande = CommandeDomicileService.creer_commande(
                form_data, articles_data, self.request.user
            )
            messages.success(self.request, f'Commande {commande.reference} créée avec succès!')
            return redirect('lavage_meuble:dom_detail', pk=commande.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class DomicileStatutView(LavageMeublePermissionMixin, DetailView):
    model = CommandeDomicileModel
    template_name = 'lavage_meuble/dom_detail.html'
    context_object_name = 'commande'
    
    def post(self, request, *args, **kwargs):
        commande = self.get_object()
        
        try:
            updated_commande = CommandeDomicileService.changer_statut(commande.id, request.user)
            messages.success(request, f'Statut changé: {updated_commande.get_statut_display()}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect('lavage_meuble:dom_detail', pk=commande.id)


class DomicileRecuView(LavageMeublePermissionMixin, DetailView):
    model = CommandeDomicileModel
    template_name = 'lavage_meuble/dom_recu.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'domicile'
        
        # Générer les données du reçu
        recu_data = CommandeDomicileService.generer_recu(self.object.id)
        context['recu'] = recu_data
        
        return context
    
    def get(self, request, *args, **kwargs):
        commande = self.get_object()
        
        if commande.statut != 'termine':
            messages.error(request, 'Le reçu n\'est disponible que pour les commandes terminées.')
            return redirect('lavage_meuble:dom_detail', pk=commande.id)
        
        # Si format PDF demandé
        if request.GET.get('format') == 'pdf':
            return self.generate_pdf(commande)
        
        return super().get(request, *args, **kwargs)
    
    def generate_pdf(self, commande):
        """Génère un PDF du reçu"""
        recu_data = CommandeDomicileService.generer_recu(commande.id)
        
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # En-tête
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 50, "REÇU - SERVICE DOMICILE")
        
        # Informations
        p.setFont("Helvetica", 12)
        y_position = height - 100
        
        p.drawString(50, y_position, f"Référence: {recu_data['reference']}")
        y_position -= 20
        p.drawString(50, y_position, f"Date: {recu_data['date'].strftime('%d/%m/%Y %H:%M')}")
        y_position -= 20
        p.drawString(50, y_position, f"Adresse: {recu_data['adresse']}")
        y_position -= 30
        
        # Client
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Client:")
        p.setFont("Helvetica", 12)
        y_position -= 20
        p.drawString(50, y_position, f"Nom: {recu_data['client']['nom']}")
        y_position -= 15
        p.drawString(50, y_position, f"Téléphone: {recu_data['client']['telephone']}")
        y_position -= 30
        
        # Articles
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Articles:")
        y_position -= 20
        
        for article in recu_data['articles']:
            p.setFont("Helvetica", 10)
            p.drawString(70, y_position, f"{article['type_meuble']} - {article['prestation']}")
            y_position -= 15
            p.drawString(70, y_position, f"  {article['longueur']}m x {article['largeur']}m = {article['surface']:.2f}m²")
            y_position -= 15
            p.drawString(70, y_position, f"  {article['prix_m2']} MRU/m² = {article['sous_total']:.2f} MRU")
            y_position -= 25
        
        # Total
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y_position, f"Total: {recu_data['paiement']['montant_total']:.2f} MRU")
        y_position -= 20
        p.setFont("Helvetica", 10)
        p.drawString(50, y_position, f"Mode de paiement: {recu_data['paiement']['mode']}")
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf')


class MagasinListView(LavageMeublePermissionMixin, ListView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_list.html'
    context_object_name = 'commandes'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = CommandeMagasinService.get_commandes_today()
        
        # Filtrage par statut
        statut = self.request.GET.get('statut')
        if statut:
            queryset = queryset.filter(statut=statut)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'magasin'
        context['statuts'] = CommandeMagasinModel.STATUT_CHOICES
        context['alertes'] = CommandeMagasinService.get_alertes_retrait()
        return context


class MagasinDetailView(LavageMeublePermissionMixin, DetailView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_detail.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'magasin'
        return context


class MagasinCreateView(CreateCommandeRequiredMixin, CreateView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_create.html'
    fields = ['client', 'date_depot', 'date_prevue', 'mode_paiement', 'notes', 'avance']
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'magasin'
        context['types_meuble'] = TypeMeubleService.get_all_types()
        context['prestations_meuble'] = PrestationMeubleService.get_all_prestations()
        return context
    
    def form_valid(self, form):
        # Récupérer les articles depuis le POST
        articles_data = []
        articles_count = int(self.request.POST.get('articles_count', 1))
        
        for i in range(articles_count):
            if self.request.POST.get(f'type_meuble_{i}') and self.request.POST.get(f'prestation_{i}'):
                articles_data.append({
                    'type_meuble_id': self.request.POST.get(f'type_meuble_{i}'),
                    'prestation_id': self.request.POST.get(f'prestation_{i}'),
                    'longueur': float(self.request.POST.get(f'longueur_{i}')),
                    'largeur': float(self.request.POST.get(f'largeur_{i}')),
                })
        
        if not articles_data:
            messages.error(self.request, 'Veuillez ajouter au moins un article.')
            return self.form_invalid(form)
        
        try:
            commande = CommandeMagasinService.creer_commande(
                form.cleaned_data, articles_data, self.request.user
            )
            messages.success(self.request, f'Dépôt {commande.reference} créé avec succès!')
            return redirect('lavage_meuble:mag_detail', pk=commande.id)
        except Exception as e:
            messages.error(self.request, f'Erreur: {str(e)}')
            return self.form_invalid(form)


class MagasinStatutView(LavageMeublePermissionMixin, DetailView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_detail.html'
    context_object_name = 'commande'
    
    def post(self, request, *args, **kwargs):
        commande = self.get_object()
        
        try:
            updated_commande = CommandeMagasinService.changer_statut(commande.id, request.user)
            messages.success(request, f'Statut changé: {updated_commande.get_statut_display()}')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect('lavage_meuble:mag_detail', pk=commande.id)


class MagasinTicketView(LavageMeublePermissionMixin, DetailView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_ticket.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'magasin'
        
        # Générer les données du ticket
        ticket_data = CommandeMagasinService.generer_ticket(self.object.id)
        context['ticket'] = ticket_data
        
        return context


class MagasinSoldeView(LoginRequiredMixin, DetailView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_detail.html'
    context_object_name = 'commande'
    
    def post(self, request, *args, **kwargs):
        commande = self.get_object()
        mode_paiement = request.POST.get('mode_paiement')
        
        try:
            updated_commande = CommandeMagasinService.encaisser_solde(
                commande.id, mode_paiement, request.user
            )
            messages.success(request, f'Solde encaissé: {updated_commande.reste_a_payer} MRU')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
        
        return redirect('lavage_meuble:mag_detail', pk=commande.id)


class MagasinRecuView(LoginRequiredMixin, DetailView):
    model = CommandeMagasinModel
    template_name = 'lavage_meuble/mag_recu.html'
    context_object_name = 'commande'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app_name'] = 'lavage_meuble'
        context['section'] = 'magasin'
        
        # Générer les données du reçu
        recu_data = CommandeMagasinService.generer_recu(self.object.id)
        context['recu'] = recu_data
        
        return context
    
    def get(self, request, *args, **kwargs):
        commande = self.get_object()
        
        if commande.statut != 'recupere':
            messages.error(request, 'Le reçu n\'est disponible que pour les commandes récupérées.')
            return redirect('lavage_meuble:mag_detail', pk=commande.id)
        
        # Si format PDF demandé
        if request.GET.get('format') == 'pdf':
            return self.generate_pdf(commande)
        
        return super().get(request, *args, **kwargs)
    
    def generate_pdf(self, commande):
        """Génère un PDF du reçu final"""
        recu_data = CommandeMagasinService.generer_recu(commande.id)
        
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # En-tête
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 50, "REÇU FINAL - DÉPÔT MAGASIN")
        
        # Informations
        p.setFont("Helvetica", 12)
        y_position = height - 100
        
        p.drawString(50, y_position, f"Référence: {recu_data['reference']}")
        y_position -= 20
        p.drawString(50, y_position, f"Date: {recu_data['date_recupere'].strftime('%d/%m/%Y %H:%M')}")
        y_position -= 30
        
        # Client
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Client:")
        p.setFont("Helvetica", 12)
        y_position -= 20
        p.drawString(50, y_position, f"Nom: {recu_data['client']['nom']}")
        y_position -= 15
        p.drawString(50, y_position, f"Téléphone: {recu_data['client']['telephone']}")
        y_position -= 30
        
        # Articles
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Articles:")
        y_position -= 20
        
        for article in recu_data['articles']:
            p.setFont("Helvetica", 10)
            p.drawString(70, y_position, f"{article['type_meuble']} - {article['prestation']}")
            y_position -= 15
            p.drawString(70, y_position, f"  {article['longueur']}m x {article['largeur']}m = {article['surface']:.2f}m²")
            y_position -= 15
            p.drawString(70, y_position, f"  {article['prix_m2']} MRU/m² = {article['sous_total']:.2f} MRU")
            y_position -= 25
        
        # Paiement
        y_position -= 10
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y_position, "Paiement:")
        y_position -= 20
        p.setFont("Helvetica", 12)
        p.drawString(50, y_position, f"Total: {recu_data['paiement']['montant_total']:.2f} MRU")
        y_position -= 15
        p.drawString(50, y_position, f"Avance: {recu_data['paiement']['avance']:.2f} MRU")
        y_position -= 15
        p.drawString(50, y_position, f"Solde: {recu_data['paiement']['solde']:.2f} MRU")
        y_position -= 15
        p.drawString(50, y_position, f"Mode: {recu_data['paiement']['mode_paiement']}")
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf')
