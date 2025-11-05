export class MMS {
  showRequiredFields() {
    const existingExtra = document.getElementById("s");

    // cria somente se ainda não existir
    if (!existingExtra) {
      const firstElem = document.getElementById("clientAmount");
      const inputS = document.createElement("input");
      inputS.id = "s";
      inputS.name = "s";
      inputS.type = "number";
      inputS.min = 1;
      inputS.step = 1;
      inputS.className = "form-control";
      inputS.placeholder = "Nº de servidores (s)";
      if (firstElem && firstElem.parentNode) {
        firstElem.parentNode.insertBefore(inputS, firstElem.nextSibling);
      }

      const secondElem = document.getElementById("clientAmount");
      const inputKEl = document.createElement("input");
      inputKEl.id = "kEl";
      inputKEl.name = "kEl";
      inputKEl.type = "number";
      inputKEl.min = 1;
      inputKEl.step = 1;
      inputKEl.className = "form-control";
      inputKEl.placeholder = "k p/ P(N>k) (opcional)";
      if (secondElem && secondElem.parentNode) {
        secondElem.parentNode.insertBefore(inputKEl, secondElem.nextSibling);
      }

      const thirdElement = document.getElementById("clientAmount");
      const inputTwEl = document.createElement("input");
      inputTwEl.id = "twEl";
      inputTwEl.name = "twEl";
      inputTwEl.type = "number";
      inputTwEl.min = 0;
      inputTwEl.step = "any";
      inputTwEl.className = "form-control";
      inputTwEl.placeholder = "tw p/ P(Tw>tw) (opcional)";
      if (thirdElement && thirdElement.parentNode) {
        thirdElement.parentNode.insertBefore(inputTwEl, thirdElement.nextSibling);
      }

      const fourthElem = document.getElementById("clientAmount");
      const inputTwqEl = document.createElement("input");
      inputTwqEl.id = "twqEl";
      inputTwqEl.name = "twqEl";
      inputTwqEl.type = "number";
      inputTwqEl.min = 0;
      inputTwqEl.step = "any";
      inputTwqEl.className = "form-control";
      inputTwqEl.placeholder = "twq p/ P(Twq>twq) (opcional)";
      if (fourthElem && fourthElem.parentNode) {
        fourthElem.parentNode.insertBefore(inputTwqEl, fourthElem.nextSibling);
      }
    }
  }

  hideRequiredFields() {
    const sEl = document.getElementById("s");
    const kEl = document.getElementById("kEl");
    const twEl = document.getElementById("twEl");
    const twqEl = document.getElementById("twqEl");

    // remove o input extra se não for o método com s
    if (sEl && sEl.parentNode) {
      sEl.parentNode.removeChild(sEl);
    }
    if (kEl && kEl.parentNode) {
      kEl.parentNode.removeChild(kEl);
    }
    if (twEl && twEl.parentNode) {
      twEl.parentNode.removeChild(twEl);
    }
    if (twqEl && twqEl.parentNode) {
      twqEl.parentNode.removeChild(twqEl);
    }
  }
}