// ### Script principal ToknId – clientes
// cuida do menu mobile, painel lateral do cliente e placeholders das ações

window.toknUI = (function () {
  // ---------- PAINEL LATERAL (DETALHES CLIENTE) ----------
  const overlaySel = ".tokn-overlay";
  const panelSel = ".tokn-panel";
  const avatarSel = "#tokn-avatar";
  const titleSel = "#tokn-panel-title";

  function togglePanel(open) {
    const overlay = document.querySelector(overlaySel);
    const panel = document.querySelector(panelSel);
    if (!overlay || !panel) return;

    const shouldOpen =
      typeof open === "boolean" ? open : !panel.classList.contains("is-open");

    if (shouldOpen) {
      panel.classList.add("is-open");
      overlay.classList.add("is-open");
      panel.setAttribute("aria-hidden", "false");
    } else {
      panel.classList.remove("is-open");
      overlay.classList.remove("is-open");
      panel.setAttribute("aria-hidden", "true");
    }
  }

  function openPanel(nome) {
    const avatar = document.querySelector(avatarSel);
    const title = document.querySelector(titleSel);

    if (title && nome) {
      title.textContent = nome;
    }

    if (avatar && nome) {
      const iniciais = nome
        .split(" ")
        .filter(Boolean)
        .slice(0, 2)
        .map((p) => p[0].toUpperCase())
        .join("");
      avatar.textContent = iniciais || "CL";
    }

    togglePanel(true);
  }

  function closePanel() {
    togglePanel(false);
  }

  // ---------- AÇÕES DE BOTÃO (PLACEHOLDER) ----------
  function newClient() {
    console.log("Novo Cliente – conectar depois com o form real.");
    alert("Ação 'Novo Cliente' ainda será conectada ao backend.");
  }

  function exportCsv() {
    console.log("Exportar CSV – conectar depois com backend.");
    alert("Ação 'Exportar CSV' ainda será conectada ao backend.");
  }

  function search(form) {
    const q = form.q?.value || "";
    console.log("Buscar clientes:", q);
    // impede submit real por enquanto
    return false;
  }

  function filter(tipo) {
    console.log("Filtro selecionado:", tipo);
  }

  // ---------- MENU MOBILE (HAMBÚRGUER) ----------
  function setupNav() {
    const shell = document.querySelector(".tokn-shell");
    const toggle = document.getElementById("toknNavToggle");
    const avatarSm = document.querySelector(".tokn-nav-avatar-sm");

    if (!shell || (!toggle && !avatarSm)) return;

    const handler = function () {
      const isOpen = shell.classList.toggle("is-nav-open");
      if (toggle) {
        toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
      }
    };

    if (toggle) toggle.addEventListener("click", handler);
    if (avatarSm) avatarSm.addEventListener("click", handler);
  }

  // ============================================================
  // MODAIS GERAIS
  // ============================================================

  function getModals() {
    return {
      overlay: document.getElementById("toknModalOverlay"),
      credit: document.getElementById("toknCreditModal"),
      success: document.getElementById("toknSuccessModal"),
      novo: document.getElementById("toknNewClientModal"),
      campaign: document.getElementById("toknCampaignModal"),
    };
  }

  function openCreditModal() {
    const { overlay, credit, success, novo, campaign } = getModals();
    if (!overlay || !credit) return;

    if (success) success.classList.remove("is-open");
    if (novo) novo.classList.remove("is-open");
    if (campaign) campaign.classList.remove("is-open");

    overlay.classList.add("is-open");
    credit.classList.add("is-open");
  }

  function openSuccessModal(linkExplorer) {
    const { overlay, credit, success, novo, campaign } = getModals();
    if (!overlay || !success) return;

    if (credit) credit.classList.remove("is-open");
    if (novo) novo.classList.remove("is-open");
    if (campaign) campaign.classList.remove("is-open");

    const linkInput = document.getElementById("tokn-success-link");
    if (linkInput) linkInput.value = linkExplorer || "";

    overlay.classList.add("is-open");
    success.classList.add("is-open");
  }

  function copySuccessLink() {
    const linkInput = document.getElementById("tokn-success-link");
    const url = linkInput?.value?.trim();
    if (!url) return;
    navigator.clipboard.writeText(url).then(
      () => alert("Link copiado!"),
      () => alert("Não foi possível copiar. Selecione e copie manualmente.")
    );
  }

  function openNewClientModal() {
    const { overlay, credit, success, novo, campaign } = getModals();
    if (!overlay || !novo) return;

    if (credit) credit.classList.remove("is-open");
    if (success) success.classList.remove("is-open");
    if (campaign) campaign.classList.remove("is-open");

    overlay.classList.add("is-open");
    novo.classList.add("is-open");
  }

  function openCampaignModal() {
    const { overlay, credit, success, novo, campaign } = getModals();
    if (!overlay || !campaign) return;

    if (credit) credit.classList.remove("is-open");
    if (success) success.classList.remove("is-open");
    if (novo) novo.classList.remove("is-open");

    overlay.classList.add("is-open");
    campaign.classList.add("is-open");
  }

  function closeModals() {
    const { overlay, credit, success, novo, campaign } = getModals();
    if (overlay) overlay.classList.remove("is-open");
    if (credit) credit.classList.remove("is-open");
    if (success) success.classList.remove("is-open");
    if (novo) novo.classList.remove("is-open");
    if (campaign) campaign.classList.remove("is-open");
  }

  // Tabs do modal "Novo Cliente"
  function initNewClientTabs() {
    const tabs = document.querySelectorAll("[data-newclient-tab]");
    const panes = document.querySelectorAll("[data-newclient-pane]");

    if (!tabs.length || !panes.length) return;

    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const target = tab.getAttribute("data-newclient-tab");

        tabs.forEach((t) => t.classList.toggle("is-active", t === tab));
        panes.forEach((p) =>
          p.classList.toggle(
            "is-active",
            p.getAttribute("data-newclient-pane") === target
          )
        );
      });
    });
  }

  // Helper bonitão de "em breve"
  function soon(feature) {
    console.log("Tokn.id – em breve:", feature);
    alert(feature + " será ativado nas próximas versões.");
  }

  // ============================================================
  // BUSCAR CLIENTE – MODAL CRÉDITO
  // ============================================================

  let buscarClienteDebounce = null;

  function toggleBuscarCliente() {
    const panel = document.getElementById("toknBuscarClientePanel");
    const input = document.getElementById("tokn-buscar-cliente-input");
    const resultsEl = document.getElementById("tokn-buscar-cliente-results");
    if (!panel || !input || !resultsEl) return;
    const estavaEscondido = panel.classList.contains("is-hidden");
    panel.classList.toggle("is-hidden", estavaEscondido ? false : true);
    if (estavaEscondido) {
      input.focus();
      if (input.value.trim()) searchClientes(input.value.trim());
      else resultsEl.innerHTML = '<div class="tokn-buscar-cliente-empty">Digite o nome do cliente para buscar</div>';
    } else {
      input.value = "";
      resultsEl.innerHTML = "";
    }
  }

  async function searchClientes(q) {
    const resultsEl = document.getElementById("tokn-buscar-cliente-results");
    if (!resultsEl) return;
    if (!q) {
      resultsEl.innerHTML = '<div class="tokn-buscar-cliente-empty">Digite o nome do cliente para buscar</div>';
      return;
    }
    resultsEl.innerHTML = '<div class="tokn-buscar-cliente-empty">Buscando...</div>';
    try {
      const base = window.API_BASE_URL || window.location.origin;
      const res = await fetch(`${base}/api/clientes/?q=${encodeURIComponent(q)}`);
      const data = await res.json();
      const clientes = data.clientes || [];
      if (clientes.length === 0) {
        resultsEl.innerHTML = '<div class="tokn-buscar-cliente-empty">Nenhum cliente encontrado</div>';
        return;
      }
      resultsEl.innerHTML = clientes.map((c) => {
        const meta = [c.telefone, c.email].filter(Boolean).join(" · ") || "Sem contato";
        return `<div class="tokn-buscar-cliente-item"
          data-carteira="${escapeHtml(c.carteira_phantom || "")}"
          data-nome="${escapeHtml(c.nome || "")}"
          data-telefone="${escapeHtml(c.telefone || "")}"
          data-email="${escapeHtml(c.email || "")}"
          data-canal="${escapeHtml(c.canal || "")}"
          data-vip="${c.vip ? '1' : '0'}"
          data-id-tokn="${escapeHtml(c.idTokn || "")}">
          <div class="tokn-buscar-cliente-nome">${escapeHtml(c.nome)}</div>
          <div class="tokn-buscar-cliente-meta">${escapeHtml(meta)}</div>
        </div>`;
      }).join("");
      resultsEl.querySelectorAll(".tokn-buscar-cliente-item").forEach((el) => {
        el.addEventListener("click", (e) => {
          e.preventDefault();
          e.stopPropagation();
          selectCliente({
            carteira_phantom: el.getAttribute("data-carteira") || "",
            nome: el.getAttribute("data-nome") || "",
            telefone: el.getAttribute("data-telefone") || "",
            email: el.getAttribute("data-email") || "",
            canal: el.getAttribute("data-canal") || "",
            vip: el.getAttribute("data-vip") === "1",
            idTokn: el.getAttribute("data-id-tokn") || "",
          });
        });
      });
    } catch (err) {
      console.error("Erro ao buscar clientes:", err);
      resultsEl.innerHTML = '<div class="tokn-buscar-cliente-empty">Erro ao buscar. Tente novamente.</div>';
    }
  }

  function escapeHtml(s) {
    if (s == null || s === undefined) return "";
    const div = document.createElement("div");
    div.textContent = String(s);
    return div.innerHTML;
  }

  function selectCliente(cliente) {
    const walletInput = document.getElementById("tokn-wallet-input");
    const panel = document.getElementById("toknBuscarClientePanel");
    const input = document.getElementById("tokn-buscar-cliente-input");
    const carteira = (cliente.carteira_phantom || "").trim();
    if (walletInput) walletInput.value = carteira;
    setFoundClient({
      nome: cliente.nome,
      telefone: cliente.telefone || "",
      email: cliente.email || "",
      canal: cliente.canal || "",
      vip: !!cliente.vip,
      idTokn: cliente.idTokn || "",
    });
    if (panel) panel.classList.add("is-hidden");
    if (input) input.value = "";
    document.getElementById("tokn-buscar-cliente-results").innerHTML = "";
  }

  function initBuscarCliente() {
    const input = document.getElementById("tokn-buscar-cliente-input");
    if (!input) return;
    input.addEventListener("input", () => {
      clearTimeout(buscarClienteDebounce);
      buscarClienteDebounce = setTimeout(() => {
        searchClientes(input.value.trim());
      }, 250);
    });
  }

  // ============================================================
  // CREDITAR MOEDAS – INTEGRAÇÃO COM API
  // ============================================================

  // Configuração da API - usa variável injetada pelo Flask ou fallback
  // Prioridade: window.API_BASE_URL (injetado pelo Flask) > fallback baseado em hostname
  const API_BASE_URL = window.API_BASE_URL || (
    window.location.hostname === 'localhost' 
      ? 'http://localhost' 
      : window.location.origin.replace(/:\d+$/, '')
  );

  // Chave privada temporária (será movida para configuração do Flask)
  const CHAVE_PRIVADA_TEMP = '5kFHkRRJe4Zqu7zsuVmokgWsDMGaAi4yi6A6DFeKfh6qNqaT5KJmsVY6v8Wz93H5mjaBtovnr9Q9PZ7cHjd8sPVk';

  // Taxa de conversão: moedas para SOL (1 moeda = 0.001 SOL)
  // TODO: Definir regra de conversão real conforme regra de negócio
  const MOEDAS_POR_SOL = 1000; // 1 SOL = 1000 moedas

  async function creditarMoedas() {
    console.log('creditarMoedas() chamada');
    const walletInput = document.getElementById('tokn-wallet-input');
    const moedasInput = document.getElementById('tokn-moedas');
    const campanhaSelect = document.getElementById('tokn-campanha');
    const valorCompraInput = document.getElementById('tokn-valor-compra');
    
    const carteiraDestino = walletInput?.value?.trim();
    const moedas = parseFloat(moedasInput?.value);
    const campanhaNome = campanhaSelect?.value?.trim() || '';
    const valorCompra = parseFloat(valorCompraInput?.value);
    
    // Validações
    if (!carteiraDestino) {
      alert('Por favor, informe o endereço da carteira Phantom do cliente.');
      if (walletInput) walletInput.focus();
      return;
    }
    
    if (moedas == null || moedas <= 0 || isNaN(moedas)) {
      alert('Por favor, informe a quantidade de moedas a creditar (valor maior que zero).');
      if (moedasInput) moedasInput.focus();
      return;
    }
    
    if (!campanhaNome) {
      alert('Por favor, selecione uma campanha.');
      if (campanhaSelect) campanhaSelect.focus();
      return;
    }
    
    // Converter moedas para SOL
    const valorSOL = moedas / MOEDAS_POR_SOL;
    
    // Desabilitar botão durante requisição
    const confirmBtn = document.querySelector('#toknCreditModal .tokn-btn--primary');
    const originalText = confirmBtn?.textContent;
    if (confirmBtn) {
      confirmBtn.disabled = true;
      confirmBtn.textContent = 'Processando...';
    }
    
    try {
      const requestBody = {
        chave_privada: CHAVE_PRIVADA_TEMP,
        carteira_destino: carteiraDestino,
        valor_minimo: false,
        valor: valorSOL,
        moedas: moedas,
        campanha: campanhaNome,
        valor_compra: isNaN(valorCompra) || valorCompra <= 0 ? null : valorCompra,
        cliente: foundClientData || undefined
      };
      const requestUrl = `${API_BASE_URL}/creditar-moedas/`;
      
      const response = await fetch(requestUrl, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestBody)
      });
      
      const data = await response.json();
      
      if (response.ok && data.sucesso) {
        const linkExplorer = data.explorer || (data.signature ? `https://explorer.solana.com/tx/${data.signature}` : '');
        closeModals();
        openSuccessModal(linkExplorer);
        foundClientData = null;
        clearFoundClient();
        // Limpar campos
        if (walletInput) walletInput.value = '';
        if (moedasInput) moedasInput.value = '';
        if (valorCompraInput) valorCompraInput.value = '';
      } else {
        const erroMsg = data.erro || data.message || 'Erro desconhecido';
        alert(`Erro ao creditar moedas: ${erroMsg}`);
      }
    } catch (error) {
      console.error('Erro ao creditar moedas:', error);
      alert('Erro ao conectar com a API. Verifique se o servidor está rodando em ' + API_BASE_URL);
    } finally {
      // Reabilitar botão
      if (confirmBtn) {
        confirmBtn.disabled = false;
        if (originalText) confirmBtn.textContent = originalText;
      }
    }
  }

  // ============================================================
  // CLIENTE IDENTIFICADO – BLOCO NO MODAL DE CRÉDITO
  // ============================================================

  let foundClientData = null;

  function setFoundClient(data) {
    const block = document.getElementById("toknFoundClient");
    const avatar = document.getElementById("toknFoundAvatar");
    const nameEl = document.getElementById("toknFoundName");
    const metaEl = document.getElementById("toknFoundMeta");
    const extraEl = document.getElementById("toknFoundExtra");
    const statusEl = document.getElementById("toknFoundStatus");

    if (!block) return;

    const nome = data?.nome || "Cliente sem nome";
    const telefone = data?.telefone || "";
    const email = data?.email || "";
    const canal = data?.canal || "";
    const vip = !!data?.vip;
    const idTokn = data?.idTokn || "";

    // Nome
    if (nameEl) nameEl.textContent = nome;

    // Contato
    const metaParts = [];
    if (telefone) metaParts.push(telefone);
    if (email) metaParts.push(email);
    if (metaEl) {
      metaEl.textContent =
        metaParts.join(" · ") || "Dados de contato não informados";
    }

    // Extra
    const extraParts = [];
    if (canal) extraParts.push(`Canal principal: ${canal}`);
    if (vip) extraParts.push("Cliente VIP");
    if (idTokn) extraParts.push(`ID Tokn: ${idTokn}`);
    if (extraEl) extraEl.textContent = extraParts.join(" · ");

    // Avatar com iniciais
    if (avatar) {
      const iniciais = nome
        .split(" ")
        .filter(Boolean)
        .slice(0, 2)
        .map((p) => p[0].toUpperCase())
        .join("");
      avatar.textContent = iniciais || "CL";
    }

    // Status
    if (statusEl) {
      statusEl.textContent = "✓ Cliente identificado com sucesso";
    }

    // Armazena dados para envio ao confirmar crédito
    foundClientData = { nome, telefone, email, canal, vip, idTokn };

    // Exibe bloco
    block.classList.remove("is-hidden");
  }

  function clearFoundClient() {
    const block = document.getElementById("toknFoundClient");
    const nameEl = document.getElementById("toknFoundName");
    const metaEl = document.getElementById("toknFoundMeta");
    const extraEl = document.getElementById("toknFoundExtra");

    if (!block) return;

    foundClientData = null;
    block.classList.add("is-hidden");

    if (nameEl) nameEl.textContent = "Nome do cliente";
    if (metaEl)
      metaEl.textContent = "+55 (11) 98888-0000 · cliente@email.com";
    if (extraEl)
      extraEl.textContent =
        "Canal principal: WhatsApp · Cliente VIP · ID Tokn: CLT-000123";
  }

  // DEBUG: simula um cliente encontrado (pra você testar visualmente)
  function debugShowFoundClient() {
    setFoundClient({
      nome: "João Silva",
      telefone: "+55 (11) 98888-1111",
      email: "joao@email.com",
      canal: "PDV",
      vip: true,
      idTokn: "CLT-000123",
    });
  }

  // ============================================================
  // CAMPANHAS – PAINEL LATERAL (já existia, mantido)
  // ============================================================

  const campOverlaySel = ".tokn-camp-overlay";
  const campPanelSel = ".tokn-camp-panel";

  function toggleCampaignPanel(open) {
    const overlay = document.querySelector(campOverlaySel);
    const panel = document.querySelector(campPanelSel);
    if (!overlay || !panel) return;

    const shouldOpen =
      typeof open === "boolean" ? open : !panel.classList.contains("is-open");

    if (shouldOpen) {
      panel.classList.add("is-open");
      overlay.classList.add("is-open");
      panel.setAttribute("aria-hidden", "false");
    } else {
      panel.classList.remove("is-open");
      overlay.classList.remove("is-open");
      panel.setAttribute("aria-hidden", "true");
    }
  }

  function openCampaignPanel(nomeCampanha) {
    const titleEl = document.getElementById("tokn-camp-title");
    if (titleEl && nomeCampanha) {
      titleEl.textContent = nomeCampanha;
    }
    toggleCampaignPanel(true);
  }

  function closeCampaignPanel() {
    toggleCampaignPanel(false);
  }

  // Busca de campanhas (placeholder só para logar no console)
  function searchCampaigns(form) {
    const q = form.q?.value || "";
    console.log("Buscar campanhas:", q);
    return false;
  }

  // ---------- INIT ----------
  document.addEventListener("DOMContentLoaded", function () {
    setupNav();
    initNewClientTabs();
    initBuscarCliente();
    
    // Adicionar event listener ao botão de confirmar crédito
    // Usar delegação de eventos para garantir que funcione mesmo se o modal não estiver no DOM
    document.addEventListener('click', function(e) {
      const target = e.target;
      if (target && target.id === 'tokn-confirm-credit-btn') {
        e.preventDefault();
        creditarMoedas();
      }
    });
  });

  // Expor API global usada no HTML
  const api = {
    openPanel,
    closePanel,
    newClient,
    exportCsv,
    search,
    filter,

    // Modais
    openCreditModal,
    openNewClientModal,
    openCampaignModal,
    openSuccessModal,
    copySuccessLink,
    toggleBuscarCliente,
    closeModals,
    soon,
    creditarMoedas,

    // Cliente identificado
    setFoundClient,
    clearFoundClient,
    debugShowFoundClient,

    // Campanhas – painel lateral
    openCampaignPanel,
    closeCampaignPanel,
    searchCampaigns,
  };
  
  return api;
})();