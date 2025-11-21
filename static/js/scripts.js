import { MM1N } from "./mm1n.js";
import { MM1K } from "./mm1k.js";
import { MMS } from "./mms.js";
import { NoInterruption } from "./no_interruption.js";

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

    const noInterruption = new NoInterruption();
    if (data_item_selected === "no-interruption" || data_item_selected === "with-interruption") {
      noInterruption.showButtons();
    } else {
      noInterruption.hideButtons();

      const lambdaInputs = document.querySelectorAll('.class-input');
      lambdaInputs.forEach(input => input.parentNode.removeChild(input));
    }

    //     if (data_item_selected === "mm1k") {
    //       showRequiredFields();
    //       mm1n.hideRequiredFieldsN();
    //     } else {
    //       hideRequiredFields();
    //     }
    //     if (data_item_selected === "mm1n") {
    //       hideRequiredFields();
    //       mm1n.showRequiredFieldsN();
    //     } else {
    //       mm1n.hideRequiredFieldsN();
    //     }

    //     // limpa os inputs e resultados
    //     document.getElementById("lambda").value = "";
    //     document.getElementById("mu").value = "";
    //     document.getElementById("clientAmount").value = "";
    // const data_item_selected = selectedMethod.target.dataset.item;
    // const mm1k = new MM1K();
    // if (data_item_selected === "mm1k") {
    //   mm1k.showRequiredFields();
    //   const k = document.getElementById("k");
    //   if (k) k.setAttribute("required", "");
    // } else {
    //   mm1k.hideRequiredFields();
    //   const k = document.getElementById("k");
    //   if (k) k.removeAttribute("required");
    // }

    // const mms = new MMS();
    // if (data_item_selected === "mms") {
    //   mms.showRequiredFields();
    //   const s = document.getElementById("s");
    //   const kEl = document.getElementById("kEl");
    //   const twEl = document.getElementById("twEl");
    //   const twqEl = document.getElementById("twqEl");

    //   if (s) s.setAttribute("required", "");
    //   if (kEl) kEl.setAttribute("required", "");
    //   if (twEl) twEl.setAttribute("required", "");
    //   if (twqEl) twqEl.setAttribute("required", "");
    // } else {
    //   mms.hideRequiredFields();
    //   const s = document.getElementById("s");
    //   const kEl = document.getElementById("kEl");
    //   const twEl = document.getElementById("twEl");
    //   const twqEl = document.getElementById("twqEl");

    //   if (s) s.removeAttribute("required");
    //   if (kEl) kEl.removeAttribute("required");
    //   if (twEl) twEl.removeAttribute("required");
    //   if (twqEl) twqEl.removeAttribute("required");
    // }

    // limpa os inputs

    const lambda = document.getElementById("lambda");
    if (lambda) lambda.value = "";

    const mu = document.getElementById("mu");
    if (mu) mu.value = "";

    const clientAmount = document.getElementById("clientAmount");
    if (clientAmount) clientAmount.value = "";

    const time = document.getElementById("time");
    if (time) time.value = "";

    const channels = document.getElementById("channels");
    if (channels) channels.value = "";

    const kElement = document.getElementById("k");
    if (kElement) kElement.value = "";

    const population = document.getElementById("population");
    if (population) population.value = "";


    // limpa os resultados
    results.innerHTML = "";
  }
});
