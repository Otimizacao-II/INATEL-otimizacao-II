async function showResults() {
  const vFloat = (id) => {
    const el = document.getElementById(id);
    return el && el.value !== "" ? parseFloat(el.value) : 0;
  };
  const vInt = (id) => {
    const el = document.getElementById(id);
    return el && el.value !== "" ? parseInt(el.value) : 0;
  };

  const inputs = {
    lambdaValue: vFloat("lambda"),
    mu: vFloat("mu"),
    k: vInt("k"),
    clientAmount: vInt("clientAmount"),
    time: vFloat("time"),
    s: vInt("s"),                          // ← era "channels"; agora está correto
    N: vInt("population"),
  };

  // inclui cv2 somente se o campo existir (M/G/1)
  const cv2El = document.getElementById("cv2");
  if (cv2El && cv2El.value !== "") {
    inputs.cv2 = parseFloat(cv2El.value);
  }

  const activeItem = document.querySelector("#menu .active");
  const selectedMethod = activeItem?.dataset?.item;
  if (!selectedMethod) return;

  try {
    const res = await fetch(`/${selectedMethod}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(inputs),
    });

    const container = document.getElementById("results");
    let results;

    try {
      results = await res.json();
    } catch {
      results = null;
    }

    if (!res.ok) {
      const msg = results?.detail || `Erro HTTP ${res.status}`;
      container.innerHTML = `
        <div class="card error">
          <h3>Erro</h3>
          <p>${msg}</p>
        </div>
      `;
      return;
    }

    // renderiza cards
    container.innerHTML = (results || [])
      .map(
        (r) => `
          <div class="card">
            <h3>${r.name}</h3>
            <p>${r.value}</p>
          </div>
        `
      )
      .join("");
  } catch (error) {
    console.error("Error fetching results:", error);
    const container = document.getElementById("results");
    container.innerHTML = `
      <div class="card error">
        <h3>Erro</h3>
        <p>${error.message || error}</p>
      </div>
    `;
  }
}
