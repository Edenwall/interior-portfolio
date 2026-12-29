/* Tabs with previous / next arrows, for every [data-tabs] block: plans (Floor / Ceiling) and details (Wine Bar / Shelving Unit). */
site.module((page) => page.querySelectorAll('[data-tabs]').forEach((root) => {
  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const panels = tabs.map((t) => document.getElementById(t.getAttribute('aria-controls')));
  const prev = root.querySelector('[data-step="-1"]');
  const next = root.querySelector('[data-step="1"]');
  let current = Math.max(0, tabs.findIndex((t) => t.getAttribute('aria-selected') === 'true'));

  /* A short dissolve from the old panel to the new one. Clicking again in the middle turns it around from where it is. */
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const ms = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--fade-tabs')) || 0;
  let turn = 0;
  let running = [];
  const settle = () => {
    running.forEach((a) => a.cancel());
    running = [];
    panels.forEach((p, i) => { p.hidden = i !== current; p.inert = false; p.classList.remove('is-crossing', 'is-leaving'); });
  };
  async function show(from) {
    const mine = ++turn;
    const next = panels[current];
    const old = panels[from];
    if (still.matches || !ms) return settle();
    if (next.hidden) {                     // wait for the drawings to be ready to paint, but never long
      await Promise.race([Promise.all([...next.querySelectorAll('img')].map((i) => i.decode().catch(() => {}))), new Promise((r) => setTimeout(r, 200))]);
      if (mine !== turn) return undefined;
    }
    const start = next.hidden ? 0 : Number(getComputedStyle(next).opacity);
    settle();
    old.hidden = false;
    old.inert = true;
    old.classList.add('is-leaving');
    [old, next].forEach((p) => p.classList.add('is-crossing'));
    const how = { duration: ms * (1 - start), easing: 'ease-in-out', fill: 'both' };
    running = [next.animate({ opacity: [start, 1] }, how), old.animate({ opacity: [1 - start, 0] }, how)];
    await Promise.all(running.map((a) => a.finished)).then(() => { if (mine === turn) settle(); }, () => {});
    return undefined;
  }

  function select(index, focus = false) {
    const from = current;
    current = Math.min(tabs.length - 1, Math.max(0, index));
    tabs.forEach((tab, i) => {
      const on = i === current;
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
    });
    prev.disabled = current === 0;
    next.disabled = current === tabs.length - 1;
    if (current !== from) show(from);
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
    btn.addEventListener('click', () => select(current + Number(btn.dataset.step)))
  );

  // The panel that is not showing is fetched once the browser is idle, so switching is instant.
  const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1500));
  idle(() => {
    root.querySelectorAll('[role="tabpanel"][hidden] img[loading="lazy"]').forEach((img) => {
      img.loading = 'eager';
    });
  });
}));
