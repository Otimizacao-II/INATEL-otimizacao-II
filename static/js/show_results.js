async function showResults() {
  const inputs = {
    lambdaValue: document.getElementById("lambda")?.value ? parseFloat(document.getElementById("lambda").value) : 0,
    mu: document.getElementById("mu")?.value ? parseFloat(document.getElementById("mu").value) : 0,
    k: document.getElementById("k")?.value ? parseInt(document.getElementById("k").value) : 0,
    clientAmount: document.getElementById("clientAmount")?.value ? parseInt(document.getElementById("clientAmount").value) : 0,
    time: document.getElementById("time")?.value ? parseFloat(document.getElementById("time").value) : 0,
    s: document.getElementById("channels")?.value ? parseInt(document.getElementById("channels").value) : 0,
    N: document.getElementById("population")?.value ? parseInt(document.getElementById("population").value) : 0,
    lambdaValue1: document.getElementById("lambda1")?.value ? parseFloat(document.getElementById("lambda1").value) : 0,
    lambdaValue2: document.getElementById("lambda2")?.value ? parseFloat(document.getElementById("lambda2").value) : 0,
    lambdaValue3: document.getElementById("lambda3")?.value ? parseFloat(document.getElementById("lambda3").value) : 0,
    lambdaValue4: document.getElementById("lambda4")?.value ? parseFloat(document.getElementById("lambda4").value) : 0,
  };

  const activeItem = document.querySelector("#menu .active");
  const selectedMethod = activeItem.dataset.item;

  try {
    const res = await fetch(`/${selectedMethod}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(inputs),
    });

    const results = await res.json();

    if (!res.ok) {
      alert(`Erro: ${results.detail}`);
      return;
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
