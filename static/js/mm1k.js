export function showRequiredFields() {
  const existingExtra = document.getElementById("k-element");

  // cria somente se ainda não existir
  if (!existingExtra) {
    const muElem = document.getElementById("mu");
    const container = document.createElement("div");
    container.id = "k-element";
    container.className = "form-group";
    container.innerHTML = `
        <input id="k" name="k" type="number" min="1" step="1" class="form-control" placeholder="Cap. do sistema (K)">`;
    if (muElem && muElem.parentNode) {
      muElem.parentNode.insertBefore(container, muElem.nextSibling);
    }
  }
}
export function hideRequiredFields() {
  const existingExtra = document.getElementById("k-element");

  // remove o input extra se não for o método com K
  if (existingExtra && existingExtra.parentNode) {
    existingExtra.parentNode.removeChild(existingExtra);
  }
  const kInput = document.getElementById("k-element");
  if (kInput) kInput.value = "";
}
