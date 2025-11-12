async function showResults() {
  const inputs = {
    lambdaValue: document.getElementById("lambda")?.value ? parseFloat(document.getElementById("lambda").value) : 0,
    mu: document.getElementById("mu")?.value ? parseFloat(document.getElementById("mu").value) : 0,
    k: document.getElementById("k")?.value ? parseInt(document.getElementById("k").value) : 0,
    clientAmount: document.getElementById("clientAmount")?.value ? parseInt(document.getElementById("clientAmount").value) : 0,
    time: document.getElementById("time")?.value ? parseFloat(document.getElementById("time").value) : 0,
    s: document.getElementById("s")?.value ? parseInt(document.getElementById("s").value) : 0,
    population: document.getElementById("population")?.value ? parseInt(document.getElementById("population").value) : 0,
  };

  const activeItem = document.querySelector("#menu .active");
  const selectedMethod = activeItem?.dataset.item;

  if (!selectedMethod) {
    console.error("Nenhum método selecionado.");
    return;
  }

  try {
    const res = await fetch(`/${selectedMethod}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(inputs)
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      const msg = err?.detail || `Erro HTTP ${res.status}`;
      throw new Error(msg);
    }

    const results = await res.json();

    // renderização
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
    const container = document.getElementById("results");
    container.innerHTML = `
      <div class="card error">
        <h3>Erro</h3>
        <p>${error.message}</p>
      </div>
    `;
  }
}
