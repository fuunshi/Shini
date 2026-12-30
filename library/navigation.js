(() => {
  const toggle = document.querySelector('.nav-toggle');
  const links = document.querySelector('.nav-links');
  if (!toggle || !links) return;
  function setOpen(open) {
    links.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'Close' : 'Menu';
  }
  toggle.addEventListener('click', () => setOpen(toggle.getAttribute('aria-expanded') !== 'true'));
  links.addEventListener('click', event => { if (event.target.closest('a')) setOpen(false); });
  document.addEventListener('click', event => { if (toggle.getAttribute('aria-expanded') === 'true' && !toggle.contains(event.target) && !links.contains(event.target)) setOpen(false); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {setOpen(false);toggle.focus();} });
  matchMedia('(min-width: 761px)').addEventListener('change', () => setOpen(false));
})();

// A résumé can be read, downloaded as the existing PDF, or printed from HTML.
document.addEventListener('click', event => {
  if (event.target.closest('[data-print]')) window.print();
});
