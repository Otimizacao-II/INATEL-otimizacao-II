export class MM1K {
  showRequiredFields() {
    const existingExtra = document.getElementById("k");

    // cria somente se ainda não existir
    if (!existingExtra) {
      const muElem = document.getElementById("mu");
      const input = document.createElement("input");
      input.id = "k";
      input.name = "k";
      input.type = "number";
      input.min = 1;
      input.step = 1;
      input.className = "form-control";
      input.placeholder = "Cap. do sistema (K)";
      if (muElem && muElem.parentNode) {
        muElem.parentNode.insertBefore(input, muElem.nextSibling);
      }
    }
  }

  hideRequiredFields() {
    const existingExtra = document.getElementById("k");

    // remove o input extra se não for o método com K
    if (existingExtra && existingExtra.parentNode) {
      existingExtra.parentNode.removeChild(existingExtra);
    }
    const kInput = document.getElementById("k");
    if (kInput) kInput.value = "";
  }
}