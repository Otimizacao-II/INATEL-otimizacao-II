import { showRequiredFields, hideRequiredFields } from "./mm1k.js";
import { MM1N } from "./mm1n.js";

// controla a seleção da sidebar
const menu = document.getElementById("menu");
const title = document.getElementById("page-title");

const mm1n = new MM1N();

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
    document
      .querySelectorAll(".sidebar a")
      .forEach((link) => link.classList.remove("active"));

    // seta como "active" o item selecionado
    selectedMethod.target.classList.add("active");

    // altera o título da página
    title.textContent = selectedMethod.target.textContent;

    const data_item_selected = selectedMethod.target.dataset.item;
    if (data_item_selected === "mm1k") {
      showRequiredFields();
      mm1n.hideRequiredFieldsN();
    } else {
      hideRequiredFields();
    }
    if (data_item_selected === "mm1n") {
      hideRequiredFields();
      mm1n.showRequiredFieldsN();
    } else {
      mm1n.hideRequiredFieldsN();
    }

    // limpa os inputs e resultados
    document.getElementById("lambda").value = "";
    document.getElementById("mu").value = "";
    document.getElementById("clientAmount").value = "";
    results.innerHTML = "";
  }
});
