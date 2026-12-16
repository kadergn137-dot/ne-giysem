// Boyama başlamadan önce tercihi uygula. Depolama kapalıysa sistem temasını izle.
(() => {
  const key = 'ne-giysem-tema';
  const system = matchMedia('(prefers-color-scheme: dark)');
  let mode = 'system';
  try {
    mode = localStorage.getItem(key) || localStorage.getItem('ng-prototip-tema') || mode;
  } catch {}
  function apply(value) {
    mode = ['light','dark','system'].includes(value) ? value : 'system';
    document.documentElement.dataset.mode = mode === 'system' ? (system.matches ? 'dark' : 'light') : mode;
    document.querySelectorAll('[data-theme]').forEach(b => b.setAttribute('aria-pressed', b.dataset.theme === mode));
  }
  apply(mode);
  system.addEventListener('change', () => apply(mode));
  window.addEventListener('storage', e => { if (e.key === key) apply(e.newValue); });
  document.addEventListener('DOMContentLoaded', () => apply(mode));
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-theme]');
    if (!b) return;
    apply(b.dataset.theme);
    try { localStorage.setItem(key, mode); } catch {}
  });
})();