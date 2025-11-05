async function showResults() {
  // Pega os dados do formulário
  const inputs = {
    lambdaValue: parseFloat(document.getElementById("lambda").value),
    mu: parseFloat(document.getElementById("mu").value),
    k: parseInt(
      document.getElementById("k") ? document.getElementById("k").value : 0
    ),
    n: parseInt(
      document.getElementById("n") ? document.getElementById("n").value : 0
    ),
    clientAmount: parseInt(document.getElementById("clientAmount").value),
  };

  const activeItem = document.querySelector("#menu .active");
  const selectedMethod = activeItem.dataset.item;

  // JSON enviado pro FastAPI
  try {
    const res = await fetch(`/${selectedMethod}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(inputs),
    });

    const results = await res.json();

    if (!res.ok) {
      alert(`Erro: ${results.detail}`);
    }

    // Cria um elemento para cada resultado
    const container = document.getElementById("results");
    container.innerHTML = results
      .map(
        (result) => `
          <div class="card">
            <h3>${result.name}</h3>
            <p>${result.value}</p>
          </div>
        `
      )
      .join("");
  } catch (error) {
    console.error("Error fetching results:", error);
  }
}
