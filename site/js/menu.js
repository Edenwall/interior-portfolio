/* Mobile menu. It listens on the document and is loaded in the head, so the button answers from the moment it is on the screen. */
(() => {
  const mobile = window.matchMedia('(max-width: 767px)');
  const parts = () => [document.querySelector('.site-header__toggle'), document.getElementById('site-nav')];

  function setOpen(open) {
    const [toggle, nav] = parts();
    if (!toggle || !nav) return;
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    document.body.style.overflow = open ? 'hidden' : '';
    document.documentElement.classList.toggle('menu-open', open);
  }
  const isOpen = () => Boolean(document.querySelector('.site-header__nav.is-open'));

  document.addEventListener('click', (e) => {
    if (e.target.closest('.site-header__toggle')) {
      const open = !isOpen();
      setOpen(open);
      if (open) document.querySelector('.site-header__nav a').focus({ preventScroll: true });
    } else if (isOpen() && e.target.closest('.site-header a')) setOpen(false);
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && isOpen()) {
      setOpen(false);
      document.querySelector('.site-header__toggle').focus();
    }
  });

  addEventListener('popstate', () => { if (isOpen()) setOpen(false); });
  mobile.addEventListener('change', () => setOpen(false));
})();
