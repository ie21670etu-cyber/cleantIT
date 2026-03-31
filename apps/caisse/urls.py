from django.urls import path
from . import views

app_name = 'caisse'

urlpatterns = [
    path('', views.CaisseIndexView.as_view(), name='index'),
    path('transactions/', views.TransactionListView.as_view(), name='transaction_list'),
    path('transactions/nouvelle/', views.TransactionCreateView.as_view(), name='transaction_create'),
    path('cloture/', views.ClotureCaisseView.as_view(), name='cloture'),
    path('cloture/<date>/', views.ClotureDetailView.as_view(), name='cloture_detail'),
]
