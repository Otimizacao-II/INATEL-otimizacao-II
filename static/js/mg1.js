export class MG1 {
  showRequiredFields() {
    // Campo CV² (coeficiente de variação ao quadrado)
    let cv2 = document.getElementById("cv2");
    if (!cv2) {
      const anchor =
        document.getElementById("clientAmount") ||
        document.getElementById("time") ||
        document.getElementById("mu");
      cv2 = document.createElement("input");
      cv2.id = "cv2";
      cv2.name = "cv2";
      cv2.type = "number";
      cv2.min = 0;
      cv2.step = "any";
      cv2.className = "form-control";
      cv2.placeholder = "Coef. de variação ao quadrado (CV²)";
      if (anchor && anchor.parentNode) {
        anchor.parentNode.insertBefore(cv2, anchor.nextSibling);
      }
    }

    // M/G/1 não usa s, K, N; apenas ocultamos (não remover!)
    const sEl = document.getElementById("s");
    if (sEl) {
      sEl.style.display = "none";
      sEl.removeAttribute("required");
    }

    const kEl = document.getElementById("k");
    if (kEl) {
      kEl.style.display = "none";
      kEl.removeAttribute("required");
    }

    const popEl = document.getElementById("population");
    if (popEl) {
      popEl.style.display = "none";
      popEl.removeAttribute("required");
    }
  }

  hideRequiredFields() {
    // remove o campo CV² criado dinamicamente
    const cv2 = document.getElementById("cv2");
    if (cv2 && cv2.parentNode) {
      cv2.parentNode.removeChild(cv2);
    }

    // reexibe campos usados por outros métodos
    const sEl = document.getElementById("s");
    if (sEl) sEl.style.display = "";

    const kEl = document.getElementById("k");
    if (kEl) kEl.style.display = "";

    const popEl = document.getElementById("population");
    if (popEl) popEl.style.display = "";
  }
}
