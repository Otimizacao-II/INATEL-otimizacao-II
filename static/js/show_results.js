async function showResults() {
  const inputs = {
    lambdaValue: document.getElementById("lambda") ? parseFloat(document.getElementById("lambda").value) : 0,
    mu: document.getElementById("mu") ? parseFloat(document.getElementById("mu").value) : 0,
    k: document.getElementById("k") ? parseInt(document.getElementById("k").value) : 0,
    clientAmount: document.getElementById("clientAmount") ? parseInt(document.getElementById("clientAmount").value) : 0,
    s: document.getElementById("s") ? parseInt(document.getElementById("s").value) : 0,
    kEl: document.getElementById("kEl") ? parseInt(document.getElementById("kEl").value) : 0,
    twEl: document.getElementById("twEl") ? parseFloat(document.getElementById("twEl").value) : 0,
    twqEl: document.getElementById("twqEl") ? parseFloat(document.getElementById("twqEl").value) : 0,
  };

  console.log(inputs.k)
  const activeItem = document.querySelector("#menu .active");
  const selectedMethod = activeItem.dataset.item;

  try {
    const res = await fetch(`/${selectedMethod}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(inputs),
    });

    const results = await res.json();

    console.log(results);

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
