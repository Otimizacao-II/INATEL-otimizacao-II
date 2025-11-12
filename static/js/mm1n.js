export class MM1N {
  showRequiredFields() {
    const existing = document.getElementById("population");
    if (!existing) {
      const anchor = document.getElementById("clientAmount");
      const input = document.createElement("input");
      input.id = "population";
      input.name = "population";
      input.type = "number";
      input.min = 1;
      input.step = 1;
      input.className = "form-control";
      input.placeholder = "Tamanho da população (N)";
      if (anchor && anchor.parentNode) {
        anchor.parentNode.insertBefore(input, anchor.nextSibling);
      }
    }

    // remover campos de outros métodos se existirem
    const sEl = document.getElementById("s");
    if (sEl && sEl.parentNode) sEl.parentNode.removeChild(sEl);
    const kEl = document.getElementById("k");
    if (kEl && kEl.parentNode) kEl.parentNode.removeChild(kEl);
  }

  hideRequiredFields() {
    const existing = document.getElementById("population");
    if (existing && existing.parentNode) {
      existing.parentNode.removeChild(existing);
    }
  }
}
