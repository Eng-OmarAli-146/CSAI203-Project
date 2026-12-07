const form = document.getElementById('attempt-form');
const holdForm = document.getElementById('hold-form');
const timer = document.getElementById('timer');
const timerBox = document.getElementById('timer-box');
const ring = document.getElementById('timer-ring');
const note = document.getElementById('save-note');
const submitButton = document.getElementById('submit-btn');
const holdButton = document.getElementById('hold-btn');
const progressBar = document.getElementById('progress-bar');
const progressText = document.getElementById('progress-text');
const questionCards = document.querySelectorAll('.q-card');
const CIRCLE = 326.73;
const totalSeconds = parseInt(timer.dataset.total, 10);
let secondsLeft = parseInt(timer.dataset.seconds, 10);
let leaving = false;

function showTime() {
  const minutes = Math.floor(secondsLeft / 60);
  const seconds = secondsLeft % 60;
  timer.textContent = String(minutes).padStart(2, '0') + ':' + String(seconds).padStart(2, '0');
  ring.style.strokeDashoffset = CIRCLE * (1 - Math.max(secondsLeft, 0) / totalSeconds);
  timerBox.classList.toggle('warn', secondsLeft <= totalSeconds * 0.25 && secondsLeft > 60);
  timerBox.classList.toggle('danger', secondsLeft <= 60);
}

function updateProgress() {
  let answered = 0;
  questionCards.forEach(function (card) {
    const done = card.querySelector('input[type=radio]:checked') !== null;
    if (done) { answered += 1; }
    card.querySelectorAll('.option-tile').forEach(function (tile) {
      tile.classList.toggle('selected', tile.querySelector('input').checked);
    });
    document.querySelector('.nav-q[data-card="' + card.id + '"]').classList.toggle('answered', done);
  });
  const total = questionCards.length;
  progressBar.style.width = (answered / total * 100) + '%';
  progressText.textContent = answered + ' / ' + total + ' answered';
  submitButton.disabled = answered < total;
  document.getElementById('submit-wrap').title = answered < total ? 'Answer all questions to submit' : '';
}

function tick() {
  if (secondsLeft <= 0) {
    clearInterval(clock);
    leaving = true;
    form.querySelector('[name=time_over]').value = '1';
    form.submit();
    return;
  }
  secondsLeft -= 1;
  showTime();
}

form.addEventListener('change', function (event) {
  if (!event.target.name || !event.target.name.startsWith('q_')) { return; }
  updateProgress();
  note.textContent = 'Saving...';
  fetch(form.dataset.saveUrl, { method: 'POST', body: new FormData(form) })
    .then(function (response) {
      if (response.status === 409) { window.location.reload(); return; }
      note.textContent = response.ok ? 'All changes saved' : 'Could not save';
    })
    .catch(function () { note.textContent = 'Could not save'; });
});

form.addEventListener('submit', function (event) {
  if (!confirm('Submit your answers now? You can not change them after this.')) {
    event.preventDefault();
    return;
  }
  leaving = true;
});

holdButton.addEventListener('click', function () {
  if (confirm('Put the quiz on hold? The timer stops until you press Resume.')) {
    leaving = true;
    holdForm.submit();
  }
});

window.addEventListener('pagehide', function () {
  if (!leaving) { navigator.sendBeacon(holdForm.action, new FormData(holdForm)); }
});
window.addEventListener('pageshow', function (event) {
  if (event.persisted) { window.location.reload(); }
});

updateProgress();
showTime();
const clock = setInterval(tick, 1000);
