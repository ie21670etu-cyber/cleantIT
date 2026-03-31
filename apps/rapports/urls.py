from django.urls import path
from . import views

app_name = 'rapports'

urlpatterns = [
    path('', views.RapportIndexView.as_view(), name='index'),
    path('ventes/', views.RapportVentesView.as_view(), name='ventes'),
    path('clients/', views.RapportClientsView.as_view(), name='clients'),
    path('employes/', views.RapportEmployesView.as_view(), name='employes'),
    path('caisse/', views.RapportCaisseView.as_view(), name='caisse'),
    path('export/csv/', views.ExportCSVView.as_view(), name='export_csv'),
    path('objectifs/', views.ObjectifListView.as_view(), name='objectif_list'),
    path('objectifs/nouveau/', views.ObjectifCreateView.as_view(), name='objectif_create'),
    path('objectifs/<int:pk>/modifier/', views.ObjectifUpdateView.as_view(), name='objectif_update'),
]
