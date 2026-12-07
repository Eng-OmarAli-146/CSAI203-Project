(function () {
  const root = document.documentElement;

  const toggle = document.getElementById('theme-toggle');
  function paintToggle() {
    if (!toggle) { return; }
    const dark = root.getAttribute('data-bs-theme') === 'dark';
    toggle.innerHTML = '<i class="bi bi-' + (dark ? 'sun-fill' : 'moon-stars-fill') + '"></i>';
  }
  if (toggle) {
    toggle.addEventListener('click', function () {
      const next = root.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-bs-theme', next);
      try { localStorage.setItem('theme', next); } catch (error) {}
      paintToggle();
    });
  }
  paintToggle();

  document.addEventListener('click', function (event) {
    const button = event.target.closest('.btn');
    if (!button || button.disabled) { return; }
    const box = button.getBoundingClientRect();
    const size = Math.max(box.width, box.height);
    const ripple = document.createElement('span');
    ripple.className = 'ripple';
    ripple.style.width = ripple.style.height = size + 'px';
    ripple.style.left = (event.clientX - box.left - size / 2) + 'px';
    ripple.style.top = (event.clientY - box.top - size / 2) + 'px';
    button.appendChild(ripple);
    setTimeout(function () { ripple.remove(); }, 700);
  });

  document.querySelectorAll('[data-count]').forEach(function (element) {
    const target = parseInt(element.dataset.count, 10);
    if (isNaN(target) || target === 0) { return; }
    const started = performance.now();
    function step(time) {
      const progress = Math.min((time - started) / 900, 1);
      element.textContent = Math.round(target * (1 - Math.pow(1 - progress, 3)));
      if (progress < 1) { requestAnimationFrame(step); }
    }
    requestAnimationFrame(step);
  });

  document.querySelectorAll('.flash-item').forEach(function (alert) {
    setTimeout(function () {
      alert.classList.add('leaving');
      setTimeout(function () { alert.remove(); }, 450);
    }, 7000);
  });

  document.querySelectorAll('[data-toggle-password]').forEach(function (button) {
    button.addEventListener('click', function () {
      const input = document.querySelector(button.dataset.togglePassword);
      const show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      button.innerHTML = '<i class="bi bi-' + (show ? 'eye-slash' : 'eye') + '"></i>';
    });
  });

  if (window.bootstrap) {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (element) { new bootstrap.Tooltip(element); });
  }
})();
