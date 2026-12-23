/* Plans: Floor Plan / Ceiling Plan tabs and the previous / next arrows. */
(() => {
  const root = document.querySelector('.plans');
  if (!root) return;

  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const panels = tabs.map((t) => document.getElementById(t.getAttribute('aria-controls')));
  const prev = root.querySelector('[data-plans-step="-1"]');
  const next = root.querySelector('[data-plans-step="1"]');
  let current = Math.max(0, tabs.findIndex((t) => t.getAttribute('aria-selected') === 'true'));

  function select(index, focus = false) {
    current = Math.min(tabs.length - 1, Math.max(0, index));
    tabs.forEach((tab, i) => {
      const on = i === current;
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
      panels[i].hidden = !on;
    });
    prev.disabled = current === 0;
    next.disabled = current === tabs.length - 1;
    if (focus) tabs[current].focus();
  }

  tabs.forEach((tab, i) => tab.addEventListener('click', () => select(i)));

  root.querySelector('[role="tablist"]').addEventListener('keydown', (e) => {
    const keys = { ArrowLeft: current - 1, ArrowRight: current + 1, Home: 0, End: tabs.length - 1 };
    if (!(e.key in keys)) return;
    e.preventDefault();
    select(keys[e.key], true);
  });

  [prev, next].forEach((btn) =>
    btn.addEventListener('click', () => select(current + Number(btn.dataset.plansStep)))
  );

  // The plan that is not showing is fetched once the browser is idle, so switching is instant.
  const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1500));
  idle(() => {
    root.querySelectorAll('.plans__panel[hidden] img[loading="lazy"]').forEach((img) => {
      img.loading = 'eager';
    });
  });
})();
