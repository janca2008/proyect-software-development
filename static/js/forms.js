// Validación en el navegador para formularios con data-validate.
// Muestra el mensaje de data-msg debajo de cada campo inválido. El servidor vuelve a validar todo.
document.addEventListener('DOMContentLoaded', () => {
  const MAX_IMAGE = 2 * 1024 * 1024;

  function helpFor(field) {
    const form = field.form;
    return form ? form.querySelector(`[data-help-for="${field.name}"]`) : null;
  }

  function check(field) {
    if (!field.willValidate || field.type === 'hidden') return true;
    const ok = field.checkValidity();
    const help = helpFor(field);
    field.classList.toggle('is-danger', !ok);
    const wrapper = field.closest('.select');
    if (wrapper) wrapper.classList.toggle('is-danger', !ok);
    if (help) {
      help.textContent = ok ? '' : (field.dataset.msg || field.validationMessage);
      help.hidden = ok;
    }
    return ok;
  }

  document.querySelectorAll('form[data-validate]').forEach(form => {
    let sending = false;
    form.addEventListener('submit', e => {
      if (sending) { e.preventDefault(); return; }  // evita doble envío (doble clic)
      let firstBad = null;
      Array.from(form.elements).forEach(f => {
        if (f.name && !check(f) && !firstBad) firstBad = f;
      });
      if (firstBad) {
        e.preventDefault();
        firstBad.focus();
        return;
      }
      sending = true;
      const btn = form.querySelector('button[type="submit"], button:not([type])');
      if (btn) btn.classList.add('is-loading');
    });
    // Al volver con el botón "atrás" el formulario debe poder enviarse otra vez
    window.addEventListener('pageshow', () => {
      sending = false;
      form.querySelectorAll('.is-loading').forEach(b => b.classList.remove('is-loading'));
    });
    form.addEventListener('input', e => { if (e.target.classList.contains('is-danger')) check(e.target); });
    form.addEventListener('change', e => { if (e.target.name) check(e.target); });
  });

  // Selector de imagen: muestra el nombre y valida tamaño/tipo antes de enviar
  document.querySelectorAll('input[type="file"][data-image]').forEach(input => {
    input.addEventListener('change', () => {
      const file = input.files[0];
      const label = input.closest('.file').querySelector('.file-name');
      let msg = '';
      if (file && file.size > MAX_IMAGE) msg = 'La imagen supera el máximo de 2 MB';
      else if (file && !['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) msg = 'Formato no permitido. Usa JPG, PNG o WEBP';
      input.setCustomValidity(msg);
      if (label) label.textContent = file ? file.name : 'Ningún archivo';
      const help = helpFor(input);
      if (help) { help.textContent = msg; help.hidden = !msg; }
    });
  });
});
