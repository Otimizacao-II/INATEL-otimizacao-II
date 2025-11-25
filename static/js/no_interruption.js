export class NoInterruption {
  hideButtons() {
    const addBtn = document.getElementById('add-classes');
    const removeBtn = document.getElementById('remove-classes');
    if (addBtn) addBtn.style.display = 'none';
    if (removeBtn) removeBtn.style.display = 'none';
  }

  showButtons() {
    const addBtn = document.getElementById('add-classes');
    const removeBtn = document.getElementById('remove-classes');
    if (addBtn) addBtn.style.display = 'block';
  }

  addClass() {
    const addBtn = document.getElementById('add-classes');
    if (!addBtn) return;

    addBtn.addEventListener('click', () => {
      const inputs = document.querySelectorAll('.class-input');
      const index = inputs.length + 1;

      const newInput = document.createElement('input');
      newInput.type = 'text';
      newInput.className = 'class-input';
      newInput.placeholder = `λ${index}`;
      newInput.id = `lambda${index}`;

      addBtn.parentNode.insertBefore(newInput, addBtn);

      const newCount = index;
      if (newCount >= 4) addBtn.style.display = 'none';

      const removeBtn = document.getElementById('remove-classes');
      if (removeBtn && newCount > 0) removeBtn.style.display = 'block';
    });
  }

  removeClass() {
    const removeBtn = document.getElementById('remove-classes');
    if (!removeBtn) return;

    removeBtn.addEventListener('click', () => {
      const inputs = document.querySelectorAll('.class-input');
      if (inputs.length === 0) return;

      const lastInput = inputs[inputs.length - 1];
      lastInput.parentNode.removeChild(lastInput);

      const newCount = inputs.length - 1;

      const addBtn = document.getElementById('add-classes');
      if (addBtn && newCount < 4) addBtn.style.display = 'block';

      const removeBtn = document.getElementById('remove-classes');
      if (removeBtn && newCount === 0) removeBtn.style.display = 'none';
    });
  }
}

const noInter = new NoInterruption();
noInter.addClass();
noInter.removeClass();