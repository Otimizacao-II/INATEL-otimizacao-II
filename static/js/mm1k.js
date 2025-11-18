export class MM1K {
  showRequiredFields() {
    const existingExtra = document.getElementById("k");

    if (!existingExtra) {
      const elem = document.getElementById("clientAmount");
      const input = document.createElement("input");
      input.id = "k";
      input.name = "k";
      input.type = "number";
      input.min = 1;
      input.step = 1;
      input.className = "form-control";
      input.placeholder = "Cap. do sistema (K)";
      if (elem && elem.parentNode) {
        elem.parentNode.insertBefore(input, elem.nextSibling);
      }
    }
  }

  hideRequiredFields() {
    const existingExtra = document.getElementById("k");

    if (existingExtra && existingExtra.parentNode) {
      existingExtra.parentNode.removeChild(existingExtra);
    }
  }
}
