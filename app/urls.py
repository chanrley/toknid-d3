from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='index'),
    path('cria-transacao/', views.cria_transacao, name='cria_transacao'),
    path('cria-transacao-mainnet/', views.cria_transacao_mainnet, name='cria_transacao_mainnet'),
    path('cria-transacao-mainnet-real/', views.cria_transacao_mainnet_real, name='cria_transacao_mainnet_real'),
    path('base/', views.base, name='base'),
    path('transacoes/', views.transacoes, name='transacoes'),
    path('campanhas/', views.campanhas, name='campanhas'),
    path('clientes/', views.clientes, name='clientes'),
    path('config_estabelecimento/', views.config_estabelecimento, name='config_estabelecimento'),
    path('config_regra_padrao/', views.config_regra_padrao, name='config_regra_padrao'),
    path('configuracoes/', views.configuracoes, name='configuracoes'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('creditar-moedas/', views.creditar_moedas, name='creditar_moedas'),
    path('api/clientes/', views.api_buscar_clientes, name='api_buscar_clientes'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

