// controla a seleção da sidebar
const menu = document.getElementById("menu");
const title = document.getElementById("page-title");

function el(id) {
  return document.getElementById(id);
}

function activeMethod() {
  const a = document.querySelector(".sidebar a.active");
  return a?.dataset?.item || "mm1";
}

function updateInputsVisibility() {
  const method = activeMethod();
  const s = el("s");
  const k = el("k");
  const tw = el("tw");
  const twq = el("twq");

  const isMM1 = method === "mm1";

  // Se os campos existirem, alterna visibilidade
  [s, k, tw, twq].forEach((inp) => {
    if (!inp) return;
    if (isMM1) {
      inp.style.display = "none";
      inp.disabled = true;
      inp.value = ""; // limpa ao trocar para MM1
    } else {
      inp.style.display = "";
      inp.disabled = false;
    }
  });
}

function clearAllInputs() {
  ["lambda", "mu", "s", "k", "tw", "twq"].forEach((id) => {
    const x = el(id);
    if (x) x.value = "";
  });
}

document.addEventListener("DOMContentLoaded", () => {
  // define o item ativo inicial
  const firstLink = menu.querySelector("a");
  if (firstLink) {
    firstLink.classList.add("active");
    title.textContent = firstLink.textContent;
  }
  updateInputsVisibility();
});

menu.addEventListener("click", (ev) => {
  const results = el("results");
  if (ev.target.tagName === "A") {
    ev.preventDefault();

    // remove o item selecionado anterior
    document
      .querySelectorAll(".sidebar a")
      .forEach((link) => link.classList.remove("active"));

    // Seta como "active" o item selecionado
    ev.target.classList.add("active");

    // altera o título da página
    title.textContent = ev.target.textContent;

    // limpa inputs e resultados
    clearAllInputs();
    if (results) results.innerHTML = "";

    // ajusta visibilidade de inputs
    updateInputsVisibility();
  }
});

async function showResults() {
  const method = activeMethod();
  const resultsBox = el("results");
  const showError = (msg) => {
    if (!resultsBox) return;
    resultsBox.innerHTML = `
      <div class="card">
        <h3>Erro</h3>
        <p>${msg}</p>
      </div>`;
  };

  // Comuns
  const lam = parseFloat(el("lambda")?.value);
  const mu = parseFloat(el("mu")?.value);

  if (isNaN(lam) || isNaN(mu)) {
    showError("Preencha λ e μ.");
    return;
  }

  let url = "";
  let payload = {};

  if (method === "mm1") {
    url = "/mm1";
    payload = {
      lambdaValue: lam, // mantém chave usada no seu backend atual
      mu: mu,
    };
  } else if (method === "mms") {
    url = "/mms";
    const sEl = el("s");
    const kEl = el("k");
    const twEl = el("tw");
    const twqEl = el("twq");

    const s = sEl ? parseInt(sEl.value) : NaN;
    if (isNaN(s) || s < 1) {
      showError("Para M/M/s, informe s (inteiro ≥ 1).");
      return;
    }

    payload = {
      lambdaValue: lam,
      mu: mu,
      s: s,
    };

    // opcionais somente se preenchidos
    if (kEl && kEl.value !== "") payload.k = parseInt(kEl.value);
    if (twEl && twEl.value !== "") payload.tw = parseFloat(twEl.value);
    if (twqEl && twqEl.value !== "") payload.twq = parseFloat(twqEl.value);
  } else {
    showError("Método ainda não implementado nesta tela.");
    return;
  }

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      let detail = `Erro HTTP ${res.status}`;
      try {
        const errJson = await res.json();
        if (errJson?.detail) detail = errJson.detail;
      } catch {}
      throw new Error(detail);
    }

    const data = await res.json();

    // /mm1 e /mms já retornam LISTA de {name, value}
    if (!Array.isArray(data)) {
      // fallback: caso em algum momento venha objeto JSON em vez de lista
      const entries = Object.entries(data).map(([name, value]) => ({ name, value }));
      renderCards(entries);
    } else {
      renderCards(data);
    }
  } catch (error) {
    showError(error.message || "Ocorreu um erro na requisição.");
  }
}

function renderCards(items) {
  const container = el("results");
  if (!container) return;
  container.innerHTML = items
    .map(
      (it) => `
      <div class="card">
        <h3>${it.name}</h3>
        <p>${it.value}</p>
      </div>`
    )
    .join("");
}
