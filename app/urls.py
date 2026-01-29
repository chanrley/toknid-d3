from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='index'),
    path('cria-transacao/', views.cria_transacao, name='cria_transacao'),
    path('cria-transacao-mainnet/', views.cria_transacao_mainnet, name='cria_transacao_mainnet'),
    path('cria-transacao-mainnet-real/', views.cria_transacao_mainnet_real, name='cria_transacao_mainnet_real'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

