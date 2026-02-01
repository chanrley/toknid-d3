from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.db import transaction as db_transaction
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
import json
import os
import re
import subprocess

from app.models import Cliente, Campanha, Transacao, Estabelecimento


def api_buscar_clientes(request):
    """
    API para buscar clientes por nome.
    GET /api/clientes/?q=termo retorna JSON: { clientes: [{ id, nome, carteira_phantom, telefone, email, canal_principal, vip, id_tokn }] }
    """
    q = (request.GET.get("q") or "").strip()
    clientes = []
    if q:
        clientes = Cliente.objects.filter(nome__icontains=q).order_by("nome")[:20]
    return JsonResponse({
        "clientes": [
            {
                "id": c.id,
                "nome": c.nome,
                "carteira_phantom": c.carteira_phantom,
                "telefone": c.telefone or "",
                "email": c.email or "",
                "canal": c.canal_principal or "",
                "vip": c.vip,
                "idTokn": c.id_tokn or "",
            }
            for c in clientes
        ]
    })


# Create your views here.
def index(request):
    """Página inicial: mesmo conteúdo e KPIs do dashboard."""
    params = _get_dashboard_params(request)
    return render(request, 'app/dashboard.html', _dashboard_context(**params))


def cria_transacao(request):
    """Template de teste para POST /cria-transacao-mainnet/."""
    return render(request, 'app/cria-transacao.html')


@require_http_methods(["POST"])
@csrf_exempt  # remover em produção e usar token CSRF ou sessão
def cria_transacao_mainnet(request):
    """
    View que espelha o contrato do cria-transacao-send-post-mainnet.ts.
    Recebe: chave_privada_base58, carteira_destino, valor_minimo (bool), valor_sol (opcional).
    Valida os campos e retorna JSON. A transação real pode ser feita pelo script TS
    ou por subprocess invocando o Node (não executar chave privada no backend em produção).
    """
    try:
        if request.content_type and "application/json" in request.content_type:
            data = json.loads(request.body)
        else:
            data = request.POST.dict()
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"ok": False, "erro": "Corpo da requisição JSON inválido"}, status=400)

    chave = (data.get("chave_privada_base58") or "").strip()
    carteira_destino = (data.get("carteira_destino") or "").strip()
    valor_minimo = data.get("valor_minimo", True)
    if isinstance(valor_minimo, str):
        valor_minimo = valor_minimo.lower() in ("1", "true", "yes")
    valor_sol = data.get("valor_sol")

    if not chave:
        return JsonResponse({"ok": False, "erro": "Chave privada inválida ou vazia"}, status=400)
    if not carteira_destino:
        return JsonResponse({"ok": False, "erro": "Carteira destino é obrigatória"}, status=400)
    # Base58 Solana: 32-44 caracteres
    if not re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", carteira_destino):
        return JsonResponse({"ok": False, "erro": "Carteira destino inválida (formato base58)"}, status=400)

    if valor_sol is not None:
        try:
            v = float(valor_sol)
            if v <= 0:
                return JsonResponse({"ok": False, "erro": "Valor deve ser maior que 0"}, status=400)
        except (TypeError, ValueError):
            return JsonResponse({"ok": False, "erro": "valor_sol deve ser um número"}, status=400)

    payload = {
        "chave_privada_base58": chave[:8] + "…",  # não devolver a chave inteira
        "carteira_destino": carteira_destino,
        "valor_minimo": valor_minimo,
        "valor_sol": float(valor_sol) if valor_sol is not None else None,
    }
    return JsonResponse({"ok": True, "tipo": "ficticia", "mensagem": "Parâmetros válidos. Use o script TS para enviar na mainnet.", "payload": payload})


def _validar_payload_transacao(data):
    """Valida payload comum às views fictícia e real. Retorna (erro_dict, None) ou (None, dados_validados)."""
    try:
        if isinstance(data, bytes):
            data = json.loads(data)
        elif hasattr(data, "read"):
            data = json.loads(data.read())
    except (json.JSONDecodeError, ValueError):
        return {"ok": False, "erro": "Corpo da requisição JSON inválido"}, None
    chave = (data.get("chave_privada_base58") or "").strip()
    carteira_destino = (data.get("carteira_destino") or "").strip()
    valor_minimo = data.get("valor_minimo", True)
    if isinstance(valor_minimo, str):
        valor_minimo = valor_minimo.lower() in ("1", "true", "yes")
    valor_sol = data.get("valor_sol")
    if not chave:
        return {"ok": False, "erro": "Chave privada inválida ou vazia"}, None
    if not carteira_destino:
        return {"ok": False, "erro": "Carteira destino é obrigatória"}, None
    if not re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", carteira_destino):
        return {"ok": False, "erro": "Carteira destino inválida (formato base58)"}, None
    if valor_sol is not None:
        try:
            v = float(valor_sol)
            if v <= 0:
                return {"ok": False, "erro": "Valor deve ser maior que 0"}, None
        except (TypeError, ValueError):
            return {"ok": False, "erro": "valor_sol deve ser um número"}, None
    return None, {
        "chave": chave,
        "carteira_destino": carteira_destino,
        "valor_minimo": valor_minimo,
        "valor_sol": float(valor_sol) if valor_sol is not None else None,
    }


@require_http_methods(["POST"])
@csrf_exempt
def cria_transacao_mainnet_real(request):
    """
    View para transação REAL na mainnet. Mesma validação que a fictícia;
    aqui pode ser integrado subprocess ao script TS ou lib Python Solana.
    """
    try:
        if request.content_type and "application/json" in request.content_type:
            data = request.body
        else:
            data = dict(request.POST)
            for k, v in data.items():
                if isinstance(v, list) and len(v) == 1:
                    data[k] = v[0]
            data = json.dumps(data).encode("utf-8")
    except Exception:
        data = request.body
    erro_resp, dados = _validar_payload_transacao(data)
    if erro_resp:
        return JsonResponse(erro_resp, status=400)

    sucesso, resp = _executar_transacao_mainnet(dados)
    if sucesso:
        return JsonResponse({
            "ok": True,
            "tipo": "real",
            "signature": resp["signature"],
            "link": resp["explorer"],
            "mensagem": "Transação enviada e confirmada na mainnet.",
        })
    return JsonResponse({"ok": False, "erro": resp.get("erro", "Transação falhou")}, status=400)


def _executar_transacao_mainnet(dados):
    """
    Executa transação na mainnet via subprocess. Retorna (sucesso, result_dict).
    result_dict: { sucesso, signature, explorer } em sucesso ou { erro } em falha.
    """
    ts_dir = os.path.join(settings.BASE_DIR, "app", "ts")
    payload_stdin = json.dumps({
        "chave_privada_base58": dados["chave"],
        "carteira_destino": dados["carteira_destino"],
        "valor_minimo": dados["valor_minimo"],
        "valor_sol": dados["valor_sol"],
    })
    use_shell = os.name == "nt"
    cmd = ["npx", "--yes", "tsx", "run-transacao.ts"] if not use_shell else "npx --yes tsx run-transacao.ts"
    try:
        proc = subprocess.run(
            cmd,
            cwd=ts_dir,
            input=payload_stdin.encode("utf-8"),
            capture_output=True,
            timeout=90,
            env={**os.environ},
            shell=use_shell,
        )
        out = (proc.stdout or b"").decode("utf-8", errors="replace").strip()
        err_out = (proc.stderr or b"").decode("utf-8", errors="replace").strip()
        if proc.returncode != 0 and not out:
            return False, {"erro": err_out or f"Processo Node retornou {proc.returncode}"}
        try:
            result = json.loads(out.split("\n")[-1] if out.count("\n") else out)
        except json.JSONDecodeError:
            return False, {"erro": out or err_out or "Resposta inválida do runner"}
        if result.get("ok") and result.get("signature"):
            sig = result["signature"]
            link = f"https://explorer.solana.com/tx/{sig}"
            return True, {"sucesso": True, "signature": sig, "explorer": link}
        return False, {"erro": result.get("erro", "Transação falhou")}
    except subprocess.TimeoutExpired:
        return False, {"erro": "Timeout ao executar transação (90s)."}
    except FileNotFoundError:
        return False, {"erro": "Node/npx não encontrado. Instale Node.js e execute npm install em app/ts."}
    except Exception as e:
        return False, {"erro": str(e)}


def _get_or_create_estabelecimento():
    """Retorna o primeiro estabelecimento ativo ou cria um padrão."""
    estab = Estabelecimento.objects.filter(ativo=True).first()
    if not estab:
        estab = Estabelecimento.objects.create(nome="Comércio Demo", ativo=True)
    return estab


@require_http_methods(["POST"])
@csrf_exempt
def creditar_moedas(request):
    """
    API para creditar moedas a partir do modal de clientes.
    Payload: chave_privada, carteira_destino, valor_minimo, valor (SOL), moedas,
             campanha, valor_compra (opc), cliente (opc: nome, telefone, email, canal, vip, idTokn).
    Retorna: { sucesso, signature, explorer } ou { erro }.
    """
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"erro": "Corpo da requisição JSON inválido"}, status=400)

    chave = (data.get("chave_privada") or data.get("chave_privada_base58") or "").strip()
    carteira_destino = (data.get("carteira_destino") or "").strip()
    valor_minimo = data.get("valor_minimo", False)
    if isinstance(valor_minimo, str):
        valor_minimo = valor_minimo.lower() in ("1", "true", "yes")
    valor_sol = data.get("valor") or data.get("valor_sol")
    moedas = data.get("moedas")
    campanha_nome = (data.get("campanha") or "").strip()
    valor_compra = data.get("valor_compra")
    cliente_data = data.get("cliente")

    if not chave:
        return JsonResponse({"erro": "Chave privada inválida ou vazia"}, status=400)
    if not carteira_destino:
        return JsonResponse({"erro": "Carteira destino é obrigatória"}, status=400)
    if not re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", carteira_destino):
        return JsonResponse({"erro": "Carteira destino inválida (formato base58)"}, status=400)
    if valor_sol is None:
        return JsonResponse({"erro": "Valor em SOL é obrigatório"}, status=400)
    try:
        v = float(valor_sol)
        if v <= 0:
            return JsonResponse({"erro": "Valor deve ser maior que 0"}, status=400)
        valor_sol = v
    except (TypeError, ValueError):
        return JsonResponse({"erro": "valor deve ser um número"}, status=400)
    if not campanha_nome:
        return JsonResponse({"erro": "Campanha é obrigatória"}, status=400)

    moedas_decimal = None
    if moedas is not None:
        try:
            m = float(moedas)
            if m <= 0:
                return JsonResponse({"erro": "Moedas devem ser maiores que 0"}, status=400)
            moedas_decimal = Decimal(str(m))
        except (TypeError, ValueError):
            return JsonResponse({"erro": "moedas deve ser um número"}, status=400)

    valor_compra_decimal = None
    if valor_compra is not None:
        try:
            vc = float(valor_compra)
            if vc > 0:
                valor_compra_decimal = Decimal(str(vc))
        except (TypeError, ValueError):
            pass

    dados = {
        "chave": chave,
        "carteira_destino": carteira_destino,
        "valor_minimo": valor_minimo,
        "valor_sol": valor_sol,
    }
    sucesso, resp = _executar_transacao_mainnet(dados)
    if not sucesso:
        return JsonResponse(resp, status=400 if "erro" in resp else 502)

    signature = resp.get("signature", "")

    try:
        with db_transaction.atomic():
            id_tokn_default = (cliente_data or {}).get("idTokn") or f"CLT-{carteira_destino[:12]}"
            cliente, _ = Cliente.objects.get_or_create(
                carteira_phantom=carteira_destino,
                defaults={
                    "nome": (cliente_data or {}).get("nome") or f"Cliente {carteira_destino[:8]}...",
                    "telefone": (cliente_data or {}).get("telefone") or "",
                    "email": (cliente_data or {}).get("email") or "",
                    "canal_principal": (cliente_data or {}).get("canal") or "",
                    "vip": bool((cliente_data or {}).get("vip")),
                    "id_tokn": id_tokn_default,
                },
            )
            if cliente_data and not _:
                cliente.nome = cliente_data.get("nome") or cliente.nome
                cliente.telefone = cliente_data.get("telefone", cliente.telefone)
                cliente.email = cliente_data.get("email", cliente.email)
                cliente.canal_principal = cliente_data.get("canal", cliente.canal_principal)
                cliente.vip = cliente_data.get("vip", cliente.vip)
                id_tokn_novo = cliente_data.get("idTokn", "")
                if id_tokn_novo and id_tokn_novo.strip():
                    cliente.id_tokn = id_tokn_novo.strip()
                cliente.save(update_fields=["nome", "telefone", "email", "canal_principal", "vip", "id_tokn", "atualizado_em"])

            campanha, _ = Campanha.objects.get_or_create(
                nome=campanha_nome,
                defaults={"ativa": True},
            )

            estabelecimento = _get_or_create_estabelecimento()

            Transacao.objects.create(
                cliente=cliente,
                campanha=campanha,
                valor_compra=valor_compra_decimal,
                moedas_creditadas=moedas_decimal or Decimal(str(valor_sol * 1000)),
                signature=signature,
                estabelecimento=estabelecimento,
            )
    except Exception as e:
        return JsonResponse({"erro": f"Erro ao gravar no banco: {str(e)}"}, status=500)

    return JsonResponse(resp)


def base(request):
    return render(request, 'app/base.html')

def transacoes(request):
    return render(request, 'app/transacoes.html')

def campanhas(request):
    return render(request, 'app/campanhas.html')

def clientes(request):
    """Página de clientes com KPIs calculados."""
    agora = datetime.now() if not getattr(settings, 'USE_TZ', True) else timezone.now()
    trinta_dias_atras = agora - timedelta(days=30)
    
    # Total de clientes cadastrados
    total_clientes = Cliente.objects.count()
    
    # Clientes ativos: clientes com pelo menos 1 transação nos últimos 30 dias
    clientes_ativos_30d = Transacao.objects.filter(
        criada_em__gte=trinta_dias_atras
    ).aggregate(n=Count('cliente', distinct=True))['n'] or 0
    
    context = {
        'total_clientes': total_clientes,
        'clientes_ativos_30d': clientes_ativos_30d,
    }
    return render(request, 'app/clientes.html', context)

def config_estabelecimento(request):
    return render(request, 'app/config_estabelecimento.html')

def config_regra_padrao(request):
    return render(request, 'app/config_regra_padrao.html')

def configuracoes(request):
    return render(request, 'app/configuracoes.html')

def _parse_date(s):
    """Retorna date ou None."""
    if not s:
        return None
    try:
        return datetime.strptime(s.strip()[:10], '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


def _dashboard_context(period_days=None, date_from=None, date_to=None):
    """Contexto para index e dashboard (período: 7/30/90 dias ou personalizado)."""
    agora = datetime.now() if not getattr(settings, 'USE_TZ', True) else timezone.now()

    if date_from is not None and date_to is not None:
        dt_from = datetime.combine(date_from, datetime.min.time())
        dt_to = datetime.combine(date_to, datetime.max.time())
        periodo_personalizado = True
        periodo_label = f"De {date_from.strftime('%d/%m/%Y')} até {date_to.strftime('%d/%m/%Y')}"
    else:
        period_days = period_days or 90
        dt_from = agora - timedelta(days=period_days)
        dt_to = agora
        periodo_personalizado = False
        periodo_label = None

    qs_periodo = Transacao.objects.filter(criada_em__gte=dt_from, criada_em__lte=dt_to)

    clientes_ativos_count = qs_periodo.values('cliente').distinct().count()

    moedas_periodo = qs_periodo.aggregate(s=Sum('moedas_creditadas'))['s'] or Decimal('0')
    moedas_anterior = Transacao.objects.filter(criada_em__lt=dt_from).aggregate(
        s=Sum('moedas_creditadas')
    )['s'] or Decimal('0')

    if moedas_anterior and moedas_anterior > 0:
        variacao = (moedas_periodo - moedas_anterior) / moedas_anterior * 100
        pct_vs_anterior = round(float(variacao), 1)
    elif moedas_periodo > 0:
        pct_vs_anterior = 100.0
    else:
        pct_vs_anterior = 0.0

    valor_compra_periodo = qs_periodo.aggregate(s=Sum('valor_compra'))['s'] or Decimal('0')

    return {
        'periodo_dias': period_days,
        'periodo_personalizado': periodo_personalizado,
        'periodo_label': periodo_label,
        'date_from': date_from,
        'date_to': date_to,
        'clientes_ativos': clientes_ativos_count,
        'clientes_ativos_pct_vs_anterior': pct_vs_anterior,
        'moedas_creditadas_90d': moedas_periodo,
        'valor_compra_90d': valor_compra_periodo,
    }


def _get_dashboard_params(request):
    """Extrai period, date_from, date_to do request.GET."""
    p = request.GET.get('period', '90')
    if p == 'custom':
        df = _parse_date(request.GET.get('from'))
        dt = _parse_date(request.GET.get('to'))
        if df and dt and df <= dt:
            return {'date_from': df, 'date_to': dt}
    if p in ('7', '30', '90'):
        return {'period_days': 7 if p == '7' else (30 if p == '30' else 90)}
    return {'period_days': 90}


def dashboard(request):
    """Dashboard com KPIs do período (GET period=7|30|90|custom&from=&to=, default 90)."""
    params = _get_dashboard_params(request)
    return render(request, 'app/dashboard.html', _dashboard_context(**params))
