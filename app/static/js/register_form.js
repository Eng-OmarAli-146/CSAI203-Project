const radios = document.querySelectorAll('input[name=account_type]');
const codeBox = document.getElementById('admin-code-box');

function updateCodeBox() {
  const chosen = document.querySelector('input[name=account_type]:checked');
  codeBox.classList.toggle('d-none', !chosen || chosen.value !== 'admin');
}

radios.forEach(function (radio) {
  radio.addEventListener('change', updateCodeBox);
});
updateCodeBox();
