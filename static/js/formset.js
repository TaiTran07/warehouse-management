document.addEventListener('click', function (event) {
  const addButton = event.target.closest('[data-formset-add]');
  if (!addButton) return;
  const containerId = addButton.getAttribute('data-formset-add');
  const container = document.getElementById(containerId);
  if (!container) return;
  const forms = container.querySelectorAll('.formset-row');
  const totalInput = container.closest('form').querySelector('input[name$="TOTAL_FORMS"]');
  if (!forms.length || !totalInput) return;
  const lastForm = forms[forms.length - 1];
  const index = parseInt(totalInput.value, 10);
  const newForm = lastForm.cloneNode(true);
  newForm.querySelectorAll('input, select, textarea').forEach((field) => {
    if (field.name) field.name = field.name.replace(/-(\d+)-/g, `-${index}-`);
    if (field.id) field.id = field.id.replace(/-(\d+)-/g, `-${index}-`);
    if (field.type === 'checkbox') field.checked = false;
    else field.value = '';
  });
  newForm.querySelectorAll('label').forEach((label) => {
    if (label.htmlFor) label.htmlFor = label.htmlFor.replace(/-(\d+)-/g, `-${index}-`);
  });
  container.appendChild(newForm);
  totalInput.value = index + 1;
});
