from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.dashboard.urls')),
    path('accounts/', include('apps.core.urls')),
    path('commandes/', include('apps.core.urls', namespace='commandes')),
    path('clients/', include('apps.clients.urls', namespace='clients')),
    path('employes/', include('apps.employes.urls', namespace='employes')),
    path('caisse/', include('apps.caisse.urls', namespace='caisse')),
    path('rapports/', include('apps.rapports.urls', namespace='rapports')),
    path('tarifs/', include('apps.tarifs.urls', namespace='tarifs')),
    path('lavage-auto/', include('apps.lavage_auto.urls', namespace='lavage_auto')),
    path('lavage-meuble/', include('apps.lavage_meuble.urls', namespace='lavage_meuble')),
    path('accounts/', include('django.contrib.auth.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Debug toolbar URLs (temporarily disabled)
    # import debug_toolbar
    # urlpatterns += [
    #     path('__debug__/', include(debug_toolbar.urls)),
    # ]
