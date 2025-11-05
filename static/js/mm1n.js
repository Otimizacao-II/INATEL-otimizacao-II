export class MM1N {
  showRequiredFieldsN() {
    const existingExtra = document.getElementById("n-element");

    // cria o campo apenas se ainda não existir
    if (!existingExtra) {
      const muElem = document.getElementById("mu");
      const container = document.createElement("div");
      container.id = "n-element";
      container.className = "form-group";
      container.innerHTML = `
        <input id="n" name="n" type="number" min="1" step="1" class="form-control" placeholder="População total (N)">
      `;
      if (muElem && muElem.parentNode) {
        muElem.parentNode.insertBefore(container, muElem.nextSibling);
      }
    }
  }

  hideRequiredFieldsN() {
    const existingExtra = document.getElementById("n-element");
    if (existingExtra && existingExtra.parentNode) {
      existingExtra.parentNode.removeChild(existingExtra);
    }
  }
}
