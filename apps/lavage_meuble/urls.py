from django.urls import path
from . import views

app_name = 'lavage_meuble'

urlpatterns = [
    path('domicile/', views.DomicileListView.as_view(), name='dom_list'),
    path('domicile/nouveau/', views.DomicileCreateView.as_view(), name='dom_create'),
    path('domicile/<int:pk>/', views.DomicileDetailView.as_view(), name='dom_detail'),
    path('domicile/<int:pk>/statut/', views.DomicileStatutView.as_view(), name='dom_statut'),
    path('domicile/<int:pk>/recu/', views.DomicileRecuView.as_view(), name='dom_recu'),
    path('magasin/', views.MagasinListView.as_view(), name='mag_list'),
    path('magasin/nouveau/', views.MagasinCreateView.as_view(), name='mag_create'),
    path('magasin/<int:pk>/', views.MagasinDetailView.as_view(), name='mag_detail'),
    path('magasin/<int:pk>/statut/', views.MagasinStatutView.as_view(), name='mag_statut'),
    path('magasin/<int:pk>/ticket/', views.MagasinTicketView.as_view(), name='mag_ticket'),
    path('magasin/<int:pk>/recu/', views.MagasinRecuView.as_view(), name='mag_recu'),
    path('magasin/<int:pk>/solde/', views.MagasinSoldeView.as_view(), name='mag_solde'),
    # API endpoints
    path('api/prestations-meuble/<int:type_meuble_id>/', views.PrestationsMeubleAPIView.as_view(), name='api_prestations_meuble'),
]
