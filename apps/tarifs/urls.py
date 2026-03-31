from django.urls import path
from . import views

app_name = 'tarifs'

urlpatterns = [
    path('', views.TarifListView.as_view(), name='list'),
    path('auto/', views.PrestationAutoListView.as_view(), name='auto_list'),
    path('auto/nouveau/', views.PrestationAutoCreateView.as_view(), name='auto_create'),
    path('auto/<int:pk>/modifier/', views.PrestationAutoUpdateView.as_view(), name='auto_update'),
    path('auto/<int:pk>/supprimer/', views.PrestationAutoDeleteView.as_view(), name='auto_delete'),
    path('meuble/', views.TarifMeubleListView.as_view(), name='meuble_list'),
    path('meuble/nouveau/', views.TarifMeubleCreateView.as_view(), name='meuble_create'),
    path('meuble/<int:pk>/modifier/', views.TarifMeubleUpdateView.as_view(), name='meuble_update'),
    path('meuble/<int:pk>/supprimer/', views.TarifMeubleDeleteView.as_view(), name='meuble_delete'),
]
