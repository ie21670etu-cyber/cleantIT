from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'core'

urlpatterns = [
    # Commandes
    path('commandes/nouvelle/', views.NouvelleCommandeView.as_view(), name='nouvelle_commande'),
    
    # Authentification
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='registration/logged_out.html'), name='logout'),
    
    # Accès refusé
    path('access-denied/', views.AccessDeniedView.as_view(), name='access_denied'),
    
    # Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Gestion des utilisateurs
    path('users/', views.UserListView.as_view(), name='users_list'),
    path('users/<int:pk>/', views.UserDetailView.as_view(), name='user_detail'),
    path('users/create/', views.UserCreateView.as_view(), name='user_create'),
    path('users/<int:pk>/edit/', views.UserUpdateView.as_view(), name='user_update'),
    
    # Gestion des permissions
    path('permissions/', views.PermissionListView.as_view(), name='permissions_list'),
    path('permissions/create/', views.PermissionCreateView.as_view(), name='permission_create'),
    
    # Gestion des sessions
    path('sessions/', views.SessionListView.as_view(), name='sessions_list'),
    
    # Journal d'actions
    path('journal/', views.JournalListView.as_view(), name='journal_list'),
    
    # API endpoints
    path('api/permissions/', views.UserPermissionsAPIView.as_view(), name='api_permissions'),
    path('api/sessions/', views.UserSessionAPIView.as_view(), name='api_sessions'),
    path('api/sessions/<str:session_key>/', views.UserSessionAPIView.as_view(), name='api_session_detail'),
]
