// controla a seleção da sidebar
const menu = document.getElementById("menu");
const title = document.getElementById("page-title");

menu.addEventListener("click", (e) => {
  if (e.target.tagName === "A") {
    e.preventDefault();

    // remove o ativo anterior
    document.querySelectorAll(".sidebar a").forEach(link => link.classList.remove("active"));

    // adiciona o ativo atual
    e.target.classList.add("active");

    // pega o valor do item clicado
    const selected = e.target.dataset.item;

    // altera o título da página dinamicamente
    title.textContent = selected;
  }

  const container = document.getElementById("results");
  container.innerHTML = "";
});

function showResults() {

  // Coleta e converte os valores dos inputs
  const number1 = parseFloat(document.getElementById("num1").value);
  const number2 = parseFloat(document.getElementById("num2").value);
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