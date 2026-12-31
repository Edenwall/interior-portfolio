/* Tabs, for every [data-tabs] block: plans (Floor / Ceiling) and details (Wine Bar / Shelving Unit).
   A second list, [data-tabs-kind], is a tab in a tab: each panel says which tab ([data-of]) and which kind ([data-kind]) it is. The kind stays when the first tab changes;
   a tab that has only one kind shows it. */
site.module((page) => page.querySelectorAll('[data-tabs]').forEach((root) => {
  const [main, sub] = root.querySelectorAll('[role="tablist"]');
  const tabs = [...main.querySelectorAll('[role="tab"]')];
  const kinds = sub ? [...sub.querySelectorAll('[role="tab"]')] : [];
  const panels = sub ? [...root.querySelectorAll('[role="tabpanel"]')] : tabs.map((t) => document.getElementById(t.getAttribute('aria-controls')));
  const chosen = (list) => Math.max(0, list.findIndex((t) => t.getAttribute('aria-selected') === 'true'));
  let at = chosen(tabs);
  let kind = chosen(kinds);
  const panelOf = (i, k) => {
    if (!sub) return i;
    const mine = panels.filter((p) => p.dataset.of === tabs[i].dataset.value);
    return panels.indexOf(mine.find((p) => p.dataset.kind === kinds[k].dataset.value) || mine[0]);
  };
  let current = panelOf(at, kind);           // the panel that shows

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

  const mark = (list, now) => list.forEach((tab, i) => {
    tab.setAttribute('aria-selected', String(i === now));
    tab.tabIndex = i === now ? 0 : -1;
  });
  function select(index, k = kind) {
    const from = current;
    at = index;
    kind = k;
    current = panelOf(at, kind);
    mark(tabs, at);
    mark(kinds, kind);
    if (sub) {
      tabs.forEach((t, i) => t.setAttribute('aria-controls', panels[panelOf(i, kind)].id));
      kinds.forEach((t, i) => t.setAttribute('aria-controls', panels[panelOf(at, i)].id));
    }
    root.dataset.tab = at;
    if (current !== from) {
      flow();
      show(from);
    }
  }

  function listen(list, bar, now, go) {
    list.forEach((tab, i) => tab.addEventListener('click', () => go(i)));
    bar.addEventListener('keydown', (e) => {
      const keys = { ArrowLeft: now() - 1, ArrowRight: now() + 1, Home: 0, End: list.length - 1 };
      if (!(e.key in keys)) return;
      e.preventDefault();
      go(Math.min(list.length - 1, Math.max(0, keys[e.key])));
      list[now()].focus();
    });
  }
  listen(tabs, main, () => at, (i) => select(i));
  if (sub) listen(kinds, sub, () => kind, (k) => select(at, k));

  // The panel that is not showing is fetched once the browser is idle, so switching is instant.
  const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1500));
  idle(() => {
    root.querySelectorAll('[role="tabpanel"][hidden] img[loading="lazy"]').forEach((img) => {
      img.loading = 'eager';
    });
  });
}));
