export class MMS {
  showRequiredFields() {
    const existingExtra = document.getElementById("s");

    // cria somente se ainda não existir
    if (!existingExtra) {
      const muElem = document.getElementById("mu");
      const input = document.createElement("input");
      input.id = "s";
      input.name = "s";
      input.type = "number";
      input.min = 1;
      input.step = 1;
      input.className = "form-control";
      input.placeholder = "Nº de servidores (s)";
      if (muElem && muElem.parentNode) {
        muElem.parentNode.insertBefore(input, muElem.nextSibling);
      }
    }
  }

  hideRequiredFields() {
    const existingExtra = document.getElementById("s");

    // remove o input extra se não for o método com s
    if (existingExtra && existingExtra.parentNode) {
      existingExtra.parentNode.removeChild(existingExtra);
    }
    const sInput = document.getElementById("s");
    if (sInput) sInput.value = "";
  }
}