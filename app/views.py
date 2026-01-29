from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
import os
import re
import subprocess

# Create your views here.
def index(request):
    return render(request, 'app/index.html')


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
            return JsonResponse({
                "ok": False,
                "erro": err_out or f"Processo Node retornou {proc.returncode}",
            }, status=502)
        try:
            result = json.loads(out.split("\n")[-1] if out.count("\n") else out)
        except json.JSONDecodeError:
            return JsonResponse({"ok": False, "erro": out or err_out or "Resposta inválida do runner"}, status=502)
        if result.get("ok") and result.get("signature"):
            sig = result["signature"]
            link = f"https://explorer.solana.com/tx/{sig}"
            return JsonResponse({
                "ok": True,
                "tipo": "real",
                "signature": sig,
                "link": link,
                "mensagem": "Transação enviada e confirmada na mainnet.",
            })
        return JsonResponse({
            "ok": False,
            "erro": result.get("erro", "Transação falhou"),
        }, status=400)
    except subprocess.TimeoutExpired:
        return JsonResponse({"ok": False, "erro": "Timeout ao executar transação (90s)."}, status=504)
    except FileNotFoundError:
        return JsonResponse({"ok": False, "erro": "Node/npx não encontrado. Instale Node.js e execute npm install em app/ts."}, status=503)
    except Exception as e:
        return JsonResponse({"ok": False, "erro": str(e)}, status=500)
