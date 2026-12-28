/* Works page: a vertical carousel of projects.
   One scroll (wheel, swipe or arrow keys) moves one project, in a loop. A click opens the project: its frame grows to the full hero, the 50% goes away
   and the title turns white. That last frame is exactly the top of the project page, so the page change itself is not seen. */
(() => {
  const root = document.querySelector('.work');
  if (!root) return;
  const originals = [...root.children];
  const n = originals.length;
  const still = matchMedia('(prefers-reduced-motion: reduce)');

  // The loop needs a few copies, so that there is always a project below the last one. Copies are hidden from screen readers and from Tab.
  while (root.children.length < Math.max(6, n * 2)) {
    originals.forEach((item) => {
      const copy = item.cloneNode(true);
      copy.setAttribute('aria-hidden', 'true');
      copy.querySelector('a').tabIndex = -1;
      root.append(copy);
    });
  }
  const items = [...root.children];
  const N = items.length;
  const remember = { get() { try { return sessionStorage.getItem('project'); } catch { return null; } }, set(v) { try { sessionStorage.setItem('project', v); } catch { /* private mode */ } } };

  let pos = Math.max(0, originals.findIndex((i) => i.querySelector('a').pathname === remember.get()));   // back from a project: start at that project
  let frame = 0;
  let busy = false;
  let opening = null;   // { item, extra } while a project grows

  const mod = (a, b) => ((a % b) + b) % b;
  let step = 1;
  function measure() {
    const probe = document.createElement('div');
    probe.style.cssText = 'position:absolute;visibility:hidden;height:calc(var(--card) + var(--card-gap))';
    root.append(probe);
    step = probe.getBoundingClientRect().height;
    probe.remove();
  }

  function draw() {
    items.forEach((item, i) => {
      const slot = mod(i - pos + 1.5, N) - 1.5;
      const push = opening && slot > 0.01 && item !== opening.item ? opening.extra : 0;
      item.style.transform = `translate3d(0, ${slot * step + push}px, 0)`;
      item.style.visibility = slot > N - 2.4 ? 'hidden' : '';
    });
  }

  const ease = (t) => (t < 0.5 ? 8 * t ** 4 : 1 - ((-2 * t + 2) ** 4) / 2);

  function run(ms, tick) {
    cancelAnimationFrame(frame);
    busy = true;
    return new Promise((done) => {
      const t0 = performance.now();
      const go = (now) => {
        const t = still.matches ? 1 : Math.min(1, Math.max(0, now - t0) / ms);
        tick(ease(t));
        if (t < 1) frame = requestAnimationFrame(go);
        else { busy = false; done(); }
      };
      frame = requestAnimationFrame(go);
    });
  }

  function moveTo(to, ms = 900) {
    const from = pos;
    return run(ms, (e) => { pos = from + (to - from) * e; draw(); }).then(() => { pos = mod(Math.round(to), N); draw(); });
  }
  const next = (d) => { if (!busy && !opening) moveTo(Math.round(pos) + d); };

  /* Wheel. A trackpad keeps sending smaller and smaller steps after the fingers left; those must not turn another project. */
  let lastTime = 0;
  let lastSize = 0;
  addEventListener('wheel', (e) => {
    if (e.ctrlKey) return;
    e.preventDefault();
    const size = Math.abs(e.deltaY) * (e.deltaMode ? 40 : 1);
    const fresh = e.timeStamp - lastTime > 160 || size > lastSize * 1.5 || (size >= 80 && size >= lastSize);
    lastTime = e.timeStamp;
    lastSize = size;
    if (busy || opening || !fresh || size < 4) return;
    next(Math.sign(e.deltaY));
  }, { passive: false });

  /* Touch: the projects follow the finger, then settle on the nearest one. */
  let touch = null;
  root.addEventListener('touchstart', (e) => {
    if (busy || opening || e.touches.length > 1) return;
    touch = { y: e.touches[0].clientY, from: pos, t: e.timeStamp, d: 0 };
  }, { passive: true });
  root.addEventListener('touchmove', (e) => {
    if (e.touches.length > 1) return;
    e.preventDefault();
    if (!touch) return;
    touch.d = touch.y - e.touches[0].clientY;
    pos = touch.from + Math.max(-1, Math.min(1, touch.d / step));
    draw();
  }, { passive: false });
  const release = (e) => {
    if (!touch) return;
    const { d, from, t } = touch;
    touch = null;
    if (!d) return;
    const fast = Math.abs(d) / Math.max(1, e.timeStamp - t) > 0.35 && Math.abs(d) > 24;
    moveTo(from + (fast || Math.abs(d) > step / 4 ? Math.sign(d) : 0), 500);
  };
  root.addEventListener('touchend', release);
  root.addEventListener('touchcancel', release);

  addEventListener('keydown', (e) => {
    const d = { ArrowDown: 1, PageDown: 1, ' ': 1, ArrowUp: -1, PageUp: -1 }[e.key];
    if (!d || e.target.closest('button')) return;
    e.preventDefault();
    next(d);
  });
  root.addEventListener('focusin', (e) => {   // Tab to a project brings it to the top
    const i = items.indexOf(e.target.closest('.work__item'));
    if (!e.target.matches(':focus-visible') || opening) return;
    root.scrollTop = 0;
    const slot = mod(i - Math.round(pos) + 1, N) - 1;
    if (slot) moveTo(Math.round(pos) + slot, 600);
  });

  /* Open a project */
  root.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (!link || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (busy || opening) return;
    const item = link.closest('.work__item');
    const hero = item.querySelector('.hero');
    const photo = item.querySelector('img');
    const title = item.querySelector('.hero__title');
    const small = hero.offsetHeight;
    hero.style.height = 'auto';
    const probe = document.createElement('div');
    probe.className = hero.className;
    document.body.append(probe);          // outside .work the frame has its full height
    const full = probe.getBoundingClientRect().height;
    probe.remove();
    hero.style.height = `${small}px`;

    const from = pos;
    const slot = Math.round(mod(items.indexOf(item) - pos + 1, N) - 1);
    opening = { item, extra: 0 };
    remember.set(link.pathname);
    crumb(item.dataset.name);
    run(900, (k) => {
      pos = from + slot * k;
      opening.extra = (full - small) * k;
      hero.style.height = `${small + (full - small) * k}px`;
      photo.style.opacity = 0.5 + 0.5 * k;
      const c = Math.round(255 * k);
      title.style.color = `rgb(${c} ${c} ${c})`;
      items.forEach((i) => { if (i !== item) i.style.opacity = 1 - k; });
      draw();
    }).then(() => { location.href = link.href; });
  });

  /* The header of the project page has "work — project". It comes in while the project opens. */
  const trail = document.querySelector('.site-header__trail');
  function crumb(name) {
    trail.classList.add('is-entering');
    trail.insertAdjacentHTML('beforeend', '<span class="site-header__sep" aria-hidden="true">—</span><a aria-current="page"></a>');
    trail.lastElementChild.textContent = name;
    trail.offsetWidth;
    trail.classList.remove('is-entering');
  }

  function reset() {
    opening = null;
    items.forEach((i) => {
      i.style.opacity = '';
      i.querySelector('.hero').style.height = '';
      i.querySelector('img').style.opacity = '';
      i.querySelector('.hero__title').style.color = '';
    });
    while (trail.children.length > 1) trail.lastElementChild.remove();
    pos = mod(Math.round(pos), N);
    measure();
    draw();
  }
  addEventListener('pageshow', (e) => { if (e.persisted) reset(); });
  addEventListener('resize', () => { measure(); draw(); });
  measure();
  draw();
})();
