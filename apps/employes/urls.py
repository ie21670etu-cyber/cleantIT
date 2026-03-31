from django.urls import path
from . import views

app_name = 'employes'

urlpatterns = [
    path('', views.EmployeListView.as_view(), name='list'),
    path('nouveau/', views.EmployeCreateView.as_view(), name='create'),
    path('<int:pk>/', views.EmployeDetailView.as_view(), name='detail'),
    path('<int:pk>/modifier/', views.EmployeUpdateView.as_view(), name='update'),
    path('<int:pk>/supprimer/', views.EmployeDeleteView.as_view(), name='delete'),
    path('pointage/', views.PointageListView.as_view(), name='pointage_list'),
    path('pointage/nouveau/', views.PointageCreateView.as_view(), name='pointage_create'),
    path('conges/', views.CongeListView.as_view(), name='conge_list'),
    path('conges/nouveau/', views.CongeCreateView.as_view(), name='conge_create'),
    path('conges/<int:pk>/approuver/', views.CongeApprouverView.as_view(), name='conge_approuver'),
]
