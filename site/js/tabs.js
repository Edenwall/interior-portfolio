/* Tabs, for every [data-tabs] block: plans (Floor / Ceiling) and details (Wine Bar / Shelving Unit). */
site.module((page) => page.querySelectorAll('[data-tabs]').forEach((root) => {
  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const panels = tabs.map((t) => document.getElementById(t.getAttribute('aria-controls')));
  let current = Math.max(0, tabs.findIndex((t) => t.getAttribute('aria-selected') === 'true'));

  /* A short dissolve from the old panel to the new one. Clicking again in the middle turns it around from where it is.
     Only what is different dissolves: in the details that is the drawings and the dots of the key plan. A label that is in the same place in both
     panels is not animated at all, so it cannot move. */
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const ms = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--fade-tabs')) || 0;
  let turn = 0;
  let running = [];
  let crossing = [];
  const settle = () => {
    running.forEach((a) => a.cancel());
    running = [];
    crossing.forEach((e) => e.classList.remove('is-crossing'));
    crossing = [];
    panels.forEach((p, i) => { p.hidden = i !== current; p.inert = i !== current; });
  };
  function parts(panel, other) {
    const drawings = [...panel.querySelectorAll('.plans__panel > picture, .details__drawing, .details__dot, [data-cross]')];
    const heads = [...panel.querySelectorAll('.details__head')];
    const twins = [...other.querySelectorAll('.details__head')];
    return drawings.concat(heads.filter((h, i) => {
      const a = h.getBoundingClientRect();
      const b = twins[i].getBoundingClientRect();
      return Math.abs(a.x - b.x) > 0.5 || Math.abs(a.y - b.y) > 0.5;
    }));
  }
  async function show(from) {
    const mine = ++turn;
    const next = panels[current];
    const old = panels[from];
    if (still.matches || !ms) return settle();
    let start = 0;
    if (running.length) start = Number(getComputedStyle(parts(next, old)[0]).opacity);
    else {                                 // wait for the drawings to be ready to paint, but never long
      await Promise.race([Promise.all([...next.querySelectorAll('img')].map((i) => i.decode().catch(() => {}))), new Promise((r) => setTimeout(r, 200))]);
      if (mine !== turn) return undefined;
    }
    settle();
    const come = parts(next, old);
    const go = parts(old, next);
    crossing = come.concat(go);
    crossing.forEach((e) => e.classList.add('is-crossing'));
    const how = { duration: ms * (1 - start), easing: 'ease-in-out', fill: 'both' };
    running = [...come.map((e) => e.animate({ opacity: [start, 1] }, how)), ...go.map((e) => e.animate({ opacity: [1 - start, 0] }, how))];
    await Promise.all(running.map((a) => a.finished)).then(() => { if (mine === turn) settle(); }, () => {});
    return undefined;
  }

  /* A section whose tabs have different heights flows from one to the other ([data-tab] in the CSS gives the height). */
  let flowing = 0;
  function flow() {
    root.classList.toggle('is-flowing', !still.matches);
    clearTimeout(flowing);
    flowing = setTimeout(() => root.classList.remove('is-flowing'), 700);
  }

  function select(index, focus = false) {
    const from = current;
    current = Math.min(tabs.length - 1, Math.max(0, index));
    tabs.forEach((tab, i) => {
      const on = i === current;
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
    });
    root.dataset.tab = current;
    if (current !== from) {
      flow();
      show(from);
    }
    if (focus) tabs[current].focus();
  }

  tabs.forEach((tab, i) => tab.addEventListener('click', () => select(i)));

  root.querySelector('[role="tablist"]').addEventListener('keydown', (e) => {
    const keys = { ArrowLeft: current - 1, ArrowRight: current + 1, Home: 0, End: tabs.length - 1 };
    if (!(e.key in keys)) return;
    e.preventDefault();
    select(keys[e.key], true);
  });

  // The panel that is not showing is fetched once the browser is idle, so switching is instant.
  const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1500));
  idle(() => {
    root.querySelectorAll('[role="tabpanel"][hidden] img[loading="lazy"]').forEach((img) => {
      img.loading = 'eager';
    });
  });
}));
