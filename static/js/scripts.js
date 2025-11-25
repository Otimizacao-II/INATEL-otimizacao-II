// static/js/scripts.js

// controla a seleção da sidebar
const menu = document.getElementById("menu");
const title = document.getElementById("page-title");

// cache de módulos ESM já carregados
const modCache = {};

// util: carrega módulo sob demanda e retorna a classe exportada (named ou default)
async function loadClass(modPath, exportName) {
  try {
    let mod = modCache[modPath];
    if (!mod) {
      mod = await import(modPath);
      modCache[modPath] = mod;
    }
    // tenta export nomeado; cai pra default se não houver
    return mod[exportName] || mod.default || null;
  } catch (e) {
    console.error(`Falha ao importar ${modPath}`, e);
    return null;
  }
}

// instancia atual para poder esconder campos ao trocar de método
let currentHandler = null;

// esconde campos comuns (fallback caso o handler não exponha hide/show)
function genericHide() {
  const ids = ["cv2"];
  ids.forEach((id) => {
    const el = document.getElementById(id);
    if (el && el.parentNode) el.parentNode.removeChild(el);
  });

  // reexibe campos base (usados por outros métodos)
  ["s", "k", "population"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.style.display = "";
  });
}

// mostra/oculta campos específicos via handler (quando existir)
function callHide(handler) {
  try {
    if (!handler) return;
    if (typeof handler.hideRequiredFieldsN === "function") handler.hideRequiredFieldsN();
    if (typeof handler.hideRequiredFields === "function") handler.hideRequiredFields();
  } catch (e) {
    // fallback para nunca quebrar o menu
    genericHide();
  }
}

function callShow(handler, selected) {
  try {
    if (!handler) return;
    // preferir método específico, senão o genérico
    if (typeof handler.showRequiredFieldsN === "function" && selected === "mm1n") {
      handler.showRequiredFieldsN();
    } else if (typeof handler.showRequiredFields === "function") {
      handler.showRequiredFields();
    }
  } catch (e) {
    console.warn("showRequiredFields falhou; seguindo sem campos extras.", e);
  }
}

// limpa inputs base
function clearInputs() {
  const clear = (id) => {
    const el = document.getElementById(id);
    if (el) el.value = "";
  };
  ["lambda", "mu", "clientAmount", "time", "s", "k", "population", "cv2"].forEach(clear);
}

document.addEventListener("DOMContentLoaded", () => {
  const firstLink = menu.querySelector("a");
  if (firstLink) {
    firstLink.classList.add("active");
    title.textContent = firstLink.textContent;
  }
});

// troca de método com import dinâmico
menu.addEventListener("click", async (evt) => {
  const results = document.getElementById("results");
  const link = evt.target.closest("a[data-item]");
  if (!link) return;

  evt.preventDefault();

  // ativo no menu
  document.querySelectorAll(".sidebar a").forEach((a) => a.classList.remove("active"));
  link.classList.add("active");
  title.textContent = link.textContent;

  const selected = link.dataset.item;

  // esconde tudo do método anterior
  callHide(currentHandler);
  genericHide();

  // carrega sob demanda o handler do método selecionado
  let HandlerClass = null;
  if (selected === "mm1k") {
    HandlerClass = await loadClass("./mm1k.js", "MM1K");
  } else if (selected === "mms") {
    HandlerClass = await loadClass("./mms.js", "MMS");
  } else if (selected === "mm1n") {
    HandlerClass = await loadClass("./mm1n.js", "MM1N");
  } else if (selected === "mg1" || selected === "7") {
    HandlerClass = await loadClass("./mg1.js", "MG1");
  } else {
    // métodos sem JS específico (ex.: mmsk, mmsn, etc.)
    HandlerClass = null;
  }

  currentHandler = HandlerClass ? new HandlerClass() : null;

  // mostra campos do método atual (se houver)
  callShow(currentHandler, selected);

  // limpa inputs e resultados
  clearInputs();
  if (results) results.innerHTML = "";
});
