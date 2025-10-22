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
    document.getElementById("number1").value = "";
    document.getElementById("number2").value = "";

    // limpa os resultados
    results.innerHTML = "";
  }

});

function showResults() {

  // Coleta e converte os valores dos inputs
  const number1 = parseFloat(document.getElementById("number1").value);
  const number2 = parseFloat(document.getElementById("number2").value);
  if (isNaN(number1) || isNaN(number2)) return;

  // Retorno do fastAPI simulado
  const results = [
    { nome: "Teste 1", valor: "1" },
    { nome: "Teste 2", valor: "2" },
    { nome: "Teste 3", valor: "3" },
    { nome: "Teste 4", valor: "4" },
    { nome: "Teste 5", valor: "5" },
    { nome: "Teste 6", valor: "6" },
    { nome: "Teste 7", valor: "7" },
    { nome: "Teste 8", valor: "8" },
  ];

  // Cria um elemento para cada resultado
  const container = document.getElementById("results");
  container.innerHTML = results
    .map(result => `
          <div class="card">
            <h3>${result.nome}</h3>
            <p>${result.valor}</p>
          </div>
        `)
    .join("");
}