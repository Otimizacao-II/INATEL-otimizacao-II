import { MM1K } from "./mm1k.js";
import { MMS } from "./mms.js";
import { MM1N } from "./mm1n.js";

// controla a seleção da sidebar
const menu = document.getElementById("menu");
const title = document.getElementById("page-title");

document.addEventListener("DOMContentLoaded", () => {
  const firstLink = menu.querySelector("a");
  if (firstLink) {
    firstLink.classList.add("active");
    title.textContent = firstLink.textContent;
  }
});

menu.addEventListener("click", (event) => {
  const link = event.target.closest("a[data-item]");
  if (!link) return;
  event.preventDefault();

  // ativa item
  menu.querySelectorAll("a").forEach(a => a.classList.remove("active"));
  link.classList.add("active");
  title.textContent = link.textContent;

  // limpa campos
  const lambdaEl = document.getElementById("lambda");
  if (lambdaEl) lambdaEl.value = "";
  const muEl = document.getElementById("mu");
  if (muEl) muEl.value = "";
  const nEl = document.getElementById("clientAmount");
  if (nEl) nEl.value = "";
  const tEl = document.getElementById("time");
  if (tEl) tEl.value = "";

  // esconde campos extras por padrão
  const mms = new MMS();
  const mm1k = new MM1K();
  const mm1n = new MM1N();

  mms.hideRequiredFields();
  mm1k.hideRequiredFields();
  mm1n.hideRequiredFields();

  // mostra campos necessários conforme método
  const selected = link.dataset.item;
  if (selected === "mms") {
    mms.showRequiredFields();
  } else if (selected === "mm1k") {
    mm1k.showRequiredFields();
  } else if (selected === "mm1n") {
    mm1n.showRequiredFields();
  }

  // zera também valores de extras
  const sEl = document.getElementById("s");
  if (sEl) sEl.value = "";
  const kEl = document.getElementById("k");
  if (kEl) kEl.value = "";
  const popEl = document.getElementById("population");
  if (popEl) popEl.value = "";

  // limpa resultados
  const results = document.getElementById("results");
  if (results) results.innerHTML = "";
});
