const list = document.getElementById('options-list');
const addButton = document.getElementById('add-option');
const MIN_OPTIONS = 2;
const MAX_OPTIONS = 6;

function renumber() {
  const rows = list.querySelectorAll('.option-row');
  rows.forEach(function (row, index) {
    row.querySelector('input[type=radio]').value = index;
    row.querySelector('.remove-option').disabled = rows.length <= MIN_OPTIONS;
  });
  addButton.disabled = rows.length >= MAX_OPTIONS;
}

addButton.addEventListener('click', function () {
  const newRow = list.querySelector('.option-row').cloneNode(true);
  newRow.querySelector('input[type=text]').value = '';
  newRow.querySelector('input[type=radio]').checked = false;
  list.appendChild(newRow);
  renumber();
});

list.addEventListener('click', function (event) {
  if (event.target.classList.contains('remove-option')) {
    event.target.closest('.option-row').remove();
    renumber();
  }
});

renumber();
