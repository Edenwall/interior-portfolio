/* Works page: a vertical carousel of projects.
   One scroll (wheel, swipe or arrow keys) moves one project, in a loop. A click on the project at the top opens it (js/site.js does the page change), a click on the one below brings it up (on a phone it opens too). Its frame grows
   to the full hero, the 50% goes away and the title turns white. On the way back the same thing runs backwards. */
site.module((page, signal) => {
  const root = page.querySelector('.work');
  if (!root) return;
  const originals = [...root.children];
  const n = originals.length;
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const phone = matchMedia('(max-width: 767px)');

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

  let pos = 0;
  let frame = 0;
  let busy = false;
  let opening = null;   // the project and its two states, while a project opens or closes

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
      const push = opening ? opening.shift + (slot > 0.01 && item !== opening.item ? opening.extra : 0) : 0;
      const y = Math.round((slot * step + push) * devicePixelRatio) / devicePixelRatio;      // whole screen pixels keep the title sharp and still
      item.style.transform = y ? `translate3d(0, ${y}px, 0)` : 'none';
      item.style.visibility = slot > N - 2.4 || slot < -0.99 ? 'hidden' : '';   // above the top or far below
    });
  }

  const out = (t) => 1 - (1 - t) ** 3;     // at full speed from the first moment, then settles

  const outSoft = (t) => 1 - (1 - t) ** 2; // on a big screen: the same start with less rush, and no slow end

  function run(ms, tick, curve = out) {
    cancelAnimationFrame(frame);
    busy = true;
    return new Promise((done) => {
      let t0 = 0;
      const go = (now) => {
        t0 = t0 || now - 16;               // moves in the very first frame
        const t = still.matches ? 1 : Math.min(1, Math.max(0, now - t0) / ms);
        tick(curve(t));
        if (t < 1) frame = requestAnimationFrame(go);
        else { busy = false; done(); }
      };
      frame = requestAnimationFrame(go);
    });
  }

  function moveTo(to, ms = phone.matches ? 520 : 800) {
    const from = pos;
    return run(ms, (e) => { pos = from + (to - from) * e; draw(); }, phone.matches ? out : outSoft).then(() => { pos = mod(Math.round(to), N); draw(); });
  }
  const next = (d) => { if (!busy && !opening) moveTo(Math.round(pos) + d); };

  /* Wheel. A trackpad keeps sending smaller and smaller steps after the fingers left; those must not turn another project. */
  let lastTime = 0;
  let lastSize = 0;
  let turned = 0;
  addEventListener('wheel', (e) => {
    if (e.ctrlKey) return;
    e.preventDefault();
    const size = Math.abs(e.deltaY) * (e.deltaMode ? 40 : 1);
    const fresh = e.timeStamp - lastTime > 160 || size > lastSize * 1.5 || (size >= 80 && size >= lastSize && e.timeStamp - turned > 700);   // the last one is a mouse that keeps turning
    lastTime = e.timeStamp;
    lastSize = size;
    if (busy || opening || !fresh || size < 4) return;
    turned = e.timeStamp;
    next(Math.sign(e.deltaY));
  }, { passive: false, signal });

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
    const d = touch.y - e.touches[0].clientY;
    touch.v = Math.abs(d - touch.d) / Math.max(1, e.timeStamp - (touch.last || touch.t));   // px in a ms, now
    touch.last = e.timeStamp;
    touch.d = d;
    pos = touch.from + Math.max(-1, Math.min(1, touch.d / step));
    draw();
  }, { passive: false });
  const release = (e) => {
    if (!touch) return;
    const { d, from, t, v = 0 } = touch;
    touch = null;
    if (!d) return;
    const speed = Math.abs(d) / Math.max(1, e.timeStamp - t);         // px in a ms
    const to = from + ((speed > 0.35 && Math.abs(d) > 24) || Math.abs(d) > step / 4 ? Math.sign(d) : 0);
    moveTo(to, Math.min(420, Math.max(200, (3 * Math.abs(to - pos) * step) / Math.max(0.1, v))));   // goes on at the speed of the finger
  };
  root.addEventListener('touchend', release);
  root.addEventListener('touchcancel', release);

  addEventListener('keydown', (e) => {
    const d = { ArrowDown: 1, PageDown: 1, ' ': 1, ArrowUp: -1, PageUp: -1 }[e.key];
    if (!d || e.target.closest('button')) return;
    e.preventDefault();
    next(d);
  }, { signal });
  root.addEventListener('focusin', (e) => {   // Tab to a project brings it to the top
    const i = items.indexOf(e.target.closest('.work__item'));
    if (!e.target.matches(':focus-visible') || opening) return;
    root.scrollTop = 0;
    const slot = mod(i - Math.round(pos) + 1, N) - 1;
    if (slot) moveTo(Math.round(pos) + slot, 600);
  });

  /* Opening and closing, driven by js/site.js: pick a project, then open(k) from 0 (as on this page) to 1 (as on the project page). */
  const place = (hero) => {                // the frame, and where the photo sits in it
    const h = hero.getBoundingClientRect();
    const p = hero.querySelector('img').getBoundingClientRect();
    return { ink: parseInt(getComputedStyle(hero.querySelector('.hero__title')).color.match(/\d+/)[0], 10), height: h.height, left: p.left - h.left, top: p.top - h.top, width: p.width };
  };
  function pick(path, atTop = false) {
    cancelAnimationFrame(frame);
    busy = false;
    touch = null;
    let item = picked && site.clean(picked.querySelector('a').pathname) === path ? picked : null;
    if (!item) item = items.find((i) => site.clean(i.querySelector('a').pathname) === path) || items[0];
    if (atTop) pos = items.indexOf(item);
    const hero = item.querySelector('.hero');
    const probe = hero.cloneNode(true);    // outside .work it looks as it does on the project page
    probe.style.cssText = 'position:absolute;left:0;right:0;top:0;visibility:hidden';
    document.body.append(probe);
    opening = { item, hero, photo: hero.querySelector('img'), title: hero.querySelector('.hero__title'), from: pos, slot: mod(items.indexOf(item) - pos + 1, N) - 1, a: place(hero), b: place(probe), extra: 0, shift: 0 };
    probe.remove();
  }
  function open(k, shift = 0) {
    const o = opening;
    const at = (key) => o.a[key] + (o.b[key] - o.a[key]) * k;
    pos = o.from + o.slot * k;
    o.extra = at('height') - o.a.height;
    o.shift = shift;
    o.hero.style.height = `${at('height')}px`;
    if (Math.abs(o.a.width - o.b.width) > 1) ['left', 'top', 'width'].forEach((key) => { o.photo.style[key] = `${at(key)}px`; });   // phone: from close up to the whole photo
    o.photo.style.opacity = 0.5 + 0.5 * k;
    const c = Math.round(at('ink'));          // the title turns white on a computer and stays black on a phone
    o.title.style.color = `rgb(${c} ${c} ${c})`;
    items.forEach((i) => { if (i !== o.item) i.style.opacity = Math.max(0, 1 - k * 1.6); });   // gone before the page text comes, back after it left
    draw();
  }
  function done() {
    opening = null;
    items.forEach((i) => {
      const p = i.querySelector('img').style;
      i.style.opacity = i.querySelector('.hero').style.height = i.querySelector('.hero__title').style.color = '';
      p.opacity = p.left = p.top = p.width = '';
    });
    draw();
  }
  let picked = null;                      // the very copy that was clicked, which is not always the first one with this address
  root.addEventListener('click', (e) => {
    const item = e.target.closest('.work__item');
    if (!item || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const slot = Math.round(mod(items.indexOf(item) - pos + 1, N) - 1);
    const lift = slot && !phone.matches;                  // on a phone the next project is almost whole, so it opens from where it is
    if (busy || opening || lift) e.preventDefault();      // js/site.js leaves a prevented click alone
    if (!busy && !opening && lift) moveTo(Math.round(pos) + slot);   // a project that is half out of view only comes up, like a scroll
    else picked = item;
  }, true);
  root.reel = { pick, open, done };

  addEventListener('resize', () => { measure(); draw(); }, { signal });
  measure();
  draw();
});
