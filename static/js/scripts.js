import { showRequiredFields, hideRequiredFields } from './mm1k.js';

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

    const data_item_selected = selectedMethod.target.dataset.item;
    if (data_item_selected === "mm1k") {
      showRequiredFields();
    } else {
      hideRequiredFields();
    }

    // limpa os inputs
    document.getElementById("lambda").value = "";
    document.getElementById("mu").value = "";
    document.getElementById("clientAmount").value = "";

    // limpa os resultados
    results.innerHTML = "";
  }
});