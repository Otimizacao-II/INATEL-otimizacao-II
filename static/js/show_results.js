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
    // lambdaValue: vFloat("lambda"),
    // mu: vFloat("mu"),
    // k: vInt("k"),
    // clientAmount: vInt("clientAmount"),
    // time: vFloat("time"),
    // s: vInt("s"),
    // N: vInt("population"),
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

  // inclui cv2 somente se o campo existir (M/G/1)
  const cv2El = document.getElementById("cv2");
  if (cv2El && cv2El.value !== "") {
    inputs.cv2 = parseFloat(cv2El.value);
  }

  // inclui lambdas opcionais do no-interruption se existirem
  // const addLambdaOpt = (id, key) => {
  //   const el = document.getElementById(id);
  //   if (el && el.value !== "") inputs[key] = parseFloat(el.value);
  // };
  // addLambdaOpt("lambda1", "lambdaValue1");
  // addLambdaOpt("lambda2", "lambdaValue2");
  // addLambdaOpt("lambda3", "lambdaValue3");
  // addLambdaOpt("lambda4", "lambdaValue4");

  const activeItem = document.querySelector("#menu .active");
  let selectedMethod = activeItem?.dataset?.item || "";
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
