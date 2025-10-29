// controla a seleção da sidebar
const menu = document.getElementById("menu");
const title = document.getElementById("page-title");

document.addEventListener("DOMContentLoaded", () => {
  // define o item ativo inicial
  const firstLink = menu.querySelector("a");
  if (firstLink) {
    firstLink.classList.add("active");
    title.textContent = firstLink.textContent;
  }
});

menu.addEventListener("click", (selectedMethod) => {
  const results = document.getElementById("results");
  if (selectedMethod.target.tagName === "A") {
    selectedMethod.preventDefault();

    // remove o item selecionado anterior
    document.querySelectorAll(".sidebar a").forEach(link => link.classList.remove("active"));

    // Seta como "active" o item selecionado
    selectedMethod.target.classList.add("active");

    // altera o título da página
    title.textContent = selectedMethod.target.textContent;

    // limpa os inputs
    document.getElementById("lambda").value = "";
    document.getElementById("mu").value = "";
    // (mínima adição) limpa campos extras se existirem
    const s = document.getElementById("s");
    const k = document.getElementById("k");
    const tw = document.getElementById("tw");
    const twq = document.getElementById("twq");
    if (s) s.value = "";
    if (k) k.value = "";
    if (tw) tw.value = "";
    if (twq) twq.value = "";

    // limpa os resultados
    results.innerHTML = "";
  }

});

async function showResults() {
  // Pega os dados do formulário (sempre λ e μ)
  const inputs = {
    lambdaValue: parseFloat(document.getElementById("lambda").value),
    mu: parseFloat(document.getElementById("mu").value)
  };

  const activeItem = document.querySelector("#menu .active");
  const selectedMethod = activeItem.dataset.item; // "mm1" ou "mms"

  // Se for M/M/s, inclui s (obrigatório) e opcionais k, tw, twq
  if (selectedMethod === "mms") {
    const sEl = document.getElementById("s");
    if (!sEl || sEl.value === "") {
      alert("Para M/M/s, informe s (número de servidores).");
      return;
    }
    inputs.s = parseInt(sEl.value);

    const kEl = document.getElementById("k");
    const twEl = document.getElementById("tw");
    const twqEl = document.getElementById("twq");

    if (kEl && kEl.value !== "") inputs.k = parseInt(kEl.value);
    if (twEl && twEl.value !== "") inputs.tw = parseFloat(twEl.value);
    if (twqEl && twqEl.value !== "") inputs.twq = parseFloat(twqEl.value);
  }

  // JSON enviado pro FastAPI
  try {
    const res = await fetch(`/${selectedMethod}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(inputs),
    });

    const results = await res.json();

    if (!res.ok) {
      alert(`Erro: ${results.detail}`);
    }

    // Cria um elemento para cada resultado
    const container = document.getElementById("results");
    container.innerHTML = results
      .map(result => `
          <div class="card">
            <h3>${result.name}</h3>
            <p>${result.value}</p>
          </div>
        `)
      .join("");
  } catch (error) {
    console.error('Error fetching results:', error);
    alert('Erro de rede ou servidor. Verifique o console.');
  }
}
