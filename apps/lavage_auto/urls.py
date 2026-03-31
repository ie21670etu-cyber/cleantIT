from django.urls import path
from . import views

app_name = 'lavage_auto'

urlpatterns = [
    path('', views.LavageAutoListView.as_view(), name='list'),
    path('nouveau/', views.LavageAutoCreateView.as_view(), name='create'),
    path('<int:pk>/', views.LavageAutoDetailView.as_view(), name='detail'),
    path('<int:pk>/statut/', views.LavageAutoStatutView.as_view(), name='statut'),
    path('<int:pk>/recu/', views.LavageAutoRecuView.as_view(), name='recu'),
]
